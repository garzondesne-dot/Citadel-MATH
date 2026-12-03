#!/usr/bin/env python3
"""모두의 던전 몬스터 스프라이트 일괄 생성기 (ComfyUI API).

사용법 (PC에서, ComfyUI 실행 중):
  python gen_monsters.py                 # monsters.json 전체
  python gen_monsters.py --only test0    # 특정 몬스터만
  python gen_monsters.py --dry-run       # 워크플로 JSON만 저장 (서버 불필요)
  python gen_monsters.py --post-only     # out/raw 의 기존 PNG만 후처리

결과: out/raw/<id>-<pose>.png (원본), out/final/mon-<id>-v1.webp (3포즈 시트, idle|attack|hurt)
의존성: pip install pillow numpy
"""
import argparse, io, json, random, sys, time, urllib.parse, urllib.request
from pathlib import Path

import numpy as np
from PIL import Image

HERE = Path(__file__).parent
RAW, FINAL = HERE / "out" / "raw", HERE / "out" / "final"
POSES = ["idle", "attack", "hurt"]


def build_workflow(cfg, prompt, seed, prefix):
    """ComfyUI API 형식 txt2img 워크플로 (체크포인트 [+LoRA])."""
    model_src, clip_src = ["1", 0], ["1", 1]
    wf = {"1": {"class_type": "CheckpointLoaderSimple", "inputs": {"ckpt_name": cfg["checkpoint"]}}}
    if cfg.get("lora"):
        wf["2"] = {"class_type": "LoraLoader", "inputs": {
            "model": ["1", 0], "clip": ["1", 1], "lora_name": cfg["lora"],
            "strength_model": cfg["lora_strength"], "strength_clip": cfg["lora_strength"]}}
        model_src, clip_src = ["2", 0], ["2", 1]
    wf.update({
        "3": {"class_type": "CLIPTextEncode", "inputs": {"text": prompt, "clip": clip_src}},
        "4": {"class_type": "CLIPTextEncode", "inputs": {"text": cfg["negative_prompt"], "clip": clip_src}},
        "5": {"class_type": "EmptyLatentImage", "inputs": {"width": cfg["width"], "height": cfg["height"], "batch_size": 1}},
        "6": {"class_type": "KSampler", "inputs": {
            "model": model_src, "positive": ["3", 0], "negative": ["4", 0], "latent_image": ["5", 0],
            "seed": seed, "steps": cfg["steps"], "cfg": cfg["cfg"],
            "sampler_name": cfg["sampler"], "scheduler": cfg["scheduler"], "denoise": 1.0}},
        "7": {"class_type": "VAEDecode", "inputs": {"samples": ["6", 0], "vae": ["1", 2]}},
        "8": {"class_type": "SaveImage", "inputs": {"images": ["7", 0], "filename_prefix": prefix}},
    })
    return wf


def api(cfg, path, data=None):
    url = cfg["server"].rstrip("/") + path
    req = urllib.request.Request(url, data=json.dumps(data).encode() if data else None,
                                 headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=60) as r:
        return r.read()


def run_prompt(cfg, wf):
    pid = json.loads(api(cfg, "/prompt", {"prompt": wf}))["prompt_id"]
    while True:
        hist = json.loads(api(cfg, f"/history/{pid}"))
        if pid in hist:
            outs = hist[pid]["outputs"]["8"]["images"][0]
            q = urllib.parse.urlencode({"filename": outs["filename"], "subfolder": outs["subfolder"], "type": outs["type"]})
            return Image.open(io.BytesIO(api(cfg, "/view?" + q))).convert("RGBA")
        time.sleep(1.0)


def key_out(img, key, tol):
    """단색(마젠타) 배경 제거 + 가장자리 번짐 억제."""
    a = np.array(img.convert("RGB")).astype(int)
    dist = np.sqrt(((a - np.array(key)) ** 2).sum(axis=2))
    out = np.array(img)
    out[..., 3] = np.where(dist < tol, 0, 255)
    # 마젠타 잔여 테두리(분홍 번짐) 제거: 불투명이지만 key에 가까운 픽셀 한 단계 침식
    alpha = out[..., 3] > 0
    er = alpha.copy()
    er[1:, :] &= alpha[:-1, :]; er[:-1, :] &= alpha[1:, :]
    er[:, 1:] &= alpha[:, :-1]; er[:, :-1] &= alpha[:, 1:]
    near = dist < tol * 1.8
    out[..., 3] = np.where(alpha & ~(near & ~er), 255, 0)
    return Image.fromarray(out, "RGBA")


def pixelize(img, grid, colors):
    """bbox 크롭 → 긴 변을 grid px로 축소(NEAREST 계열) → 팔레트 양자화(알파 보존)."""
    bbox = img.getbbox()
    if bbox:
        img = img.crop(bbox)
    s = grid / max(img.size)
    small = img.resize((max(1, round(img.width * s)), max(1, round(img.height * s))), Image.BOX)
    alpha = small.getchannel("A").point(lambda v: 255 if v > 127 else 0)
    q = small.convert("RGB").quantize(colors=colors, method=Image.MEDIANCUT, dither=Image.NONE).convert("RGB")
    q.putalpha(alpha)
    return q


def compose_sheet(tiles, tile_h):
    """각 포즈를 tile_h 높이 칸에 바닥 정렬로 배치 → 가로 3칸 시트."""
    scale = max(1, int(tile_h * 0.9 // max(t.height for t in tiles)))
    tiles = [t.resize((t.width * scale, t.height * scale), Image.NEAREST) for t in tiles]
    tw = max(t.width for t in tiles) + 40
    tw = max(tw, tile_h)
    sheet = Image.new("RGBA", (tw * len(tiles), tile_h), (0, 0, 0, 0))
    for i, t in enumerate(tiles):
        sheet.alpha_composite(t, (i * tw + (tw - t.width) // 2, tile_h - t.height - 10))
    return sheet


def postprocess(cfg, mid):
    tiles = []
    for p in POSES:
        f = RAW / f"{mid}-{p}.png"
        if not f.exists():
            print(f"  ! 없음: {f}"); return
        k = key_out(Image.open(f).convert("RGBA"), cfg["key_color"], cfg["key_tolerance"])
        tiles.append(pixelize(k, cfg["pixel_grid"], cfg["palette_colors"]))
    FINAL.mkdir(parents=True, exist_ok=True)
    out = FINAL / f"mon-{mid}-v1.webp"
    compose_sheet(tiles, cfg["tile_height"]).save(out, "WEBP", lossless=True)
    print(f"  → {out}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--only"); ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--post-only", action="store_true"); ap.add_argument("--seed", type=int)
    ap.add_argument("--variants", type=int, default=1, help="포즈당 후보 수(시드 다르게)")
    a = ap.parse_args()
    cfg = json.loads((HERE / "config.json").read_text(encoding="utf-8"))
    mons = json.loads((HERE / "monsters.json").read_text(encoding="utf-8"))
    if a.only:
        mons = [m for m in mons if m["id"] == a.only]
    RAW.mkdir(parents=True, exist_ok=True)
    for m in mons:
        print(f"[{m['id']}]")
        if not a.post_only:
            base = a.seed if a.seed is not None else random.randrange(2**31)
            for p in POSES:
                prompt = ", ".join([cfg["style_prompt"], m["desc"], cfg["poses"][p], cfg["bg_prompt"]])
                for v in range(a.variants):
                    seed = base + v
                    wf = build_workflow(cfg, prompt, seed, f"dungeon/{m['id']}-{p}")
                    name = f"{m['id']}-{p}" + (f"-v{v}" if v else "")
                    if a.dry_run:
                        (RAW / f"{name}.workflow.json").write_text(json.dumps(wf, ensure_ascii=False, indent=1), encoding="utf-8")
                        continue
                    print(f"  생성 {name} seed={seed}")
                    run_prompt(cfg, wf).save(RAW / f"{name}.png")
        if not a.dry_run:
            postprocess(cfg, m["id"])


if __name__ == "__main__":
    sys.exit(main())
