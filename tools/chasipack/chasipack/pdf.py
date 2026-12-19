"""PDF 찍기(Chromium · Edge 머리 없는 인쇄) + 만든 뒤 검사 W1 ~ W8."""
from __future__ import annotations

import glob
import os
import re
import shutil
import subprocess
import zipfile

from . import mathfmt, texfmt
from .render import LAYOUT, plain


def find_browser() -> str:
    env = os.environ.get("CHASIPACK_CHROME")
    cands = [env] if env else []
    cands += ["/opt/pw-browsers/chromium", shutil.which("chromium") or "", shutil.which("chromium-browser") or "",
              shutil.which("google-chrome") or "",
              r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
              r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
              r"C:\Program Files\Google\Chrome\Application\chrome.exe"]
    cands += sorted(glob.glob("/opt/pw-browsers/chromium-*/chrome-linux*/chrome"))
    for c in cands:
        if c and os.path.exists(c):
            return c
    raise FileNotFoundError("Chromium · Chrome · Edge 를 찾지 못함 (CHASIPACK_CHROME 에 경로를 넣으세요)")


def print_pdf(html_path: str, pdf_path: str) -> None:
    exe = find_browser()
    url = "file:///" + os.path.abspath(html_path).replace("\\", "/").lstrip("/")
    args = [exe, "--headless=new", "--disable-gpu", "--no-sandbox", "--no-pdf-header-footer",
            "--run-all-compositor-stages-before-draw", "--virtual-time-budget=4000",
            f"--print-to-pdf={os.path.abspath(pdf_path)}", url]
    r = subprocess.run(args, capture_output=True, text=True, timeout=180)
    if not os.path.exists(pdf_path) or os.path.getsize(pdf_path) < 1000:
        raise RuntimeError(f"PDF 찍기 실패: {r.stderr[-800:]}")


def _f(level, code, msg, where=""):
    return {"level": level, "code": code, "msg": msg, "where": where}


def _squash(s: str) -> str:
    return re.sub(r"\s+", "", mathfmt.plain(plain(s)))


def check_worksheet(pdf_path: str, pack: dict, printed: list[dict]) -> tuple[list[dict], dict]:
    import fitz
    out = []
    doc = fitz.open(pdf_path)
    pages = [p.get_text() for p in doc]
    info = {"pages": len(doc)}
    from .checks import choice_missing
    out += choice_missing(printed)
    main = len(doc)   # 12-16 별지 없음: 인쇄한 쪽 전부가 본문(성채 · 옛 판의 「별 지 ·」 머리가 있으면 그 앞까지)
    sheet = [i for i, t in enumerate(pages) if "별 지 ·" in t or "별 지 · " in t.replace("\n", " ")]
    if sheet:   # 별지는 새 쪽에서 시작 → 그 앞까지가 본문(긴 선택 블록이 별지 둘째 쪽으로 밀려도 본문은 그대로)
        main = min(main, sheet[0])
    info["main_pages"] = main
    if main > 2:   # 12-13 선생님 결정: 2쪽 넘는 차시는 3쪽 허용 + 안내(막지 않음)
        out.append(_f("ℹ", "W1", f"학습지 본문 {main}쪽 — 2쪽에 넣으려면 문제 몇 개나 몬스터 무리를 빼 보세요"))
    # W1 글꼴 · 블록이 쪽을 넘지 않음
    fonts = {f[3] for p in doc for f in p.get_fonts()}
    if not any("Pretendard" in f for f in fonts):
        out.append(_f("⛔", "W1", f"학습지 글꼴에 Pretendard 가 없음(.ttf 를 CHASIPACK_FONTS 에): {sorted(fonts)[:5]}"))
    t3 = sum(1 for p in doc for f in p.get_fonts() if f[2] == "Type3")
    if t3:
        out.append(_f("ℹ", "W1", f"그림 글꼴(Type3) {t3}개 — 이모지 · 기호 대체 글꼴"))
    info["fonts"] = sorted(fonts)
    starts, ends = {}, {}
    for i, t in enumerate(pages):
        for m in re.finditer(r"⟦(/?)b(\d+)⟧", t):
            (ends if m.group(1) else starts).setdefault(int(m.group(2)), i)
    nblk = len(pack["blocks"]) - (1 if pack["blocks"] and pack["blocks"][-1]["kind"] == "memo" else 0)
    for b in range(1, len(pack["blocks"]) + 1):
        if pack["blocks"][b - 1]["kind"] == "memo":
            continue
        if b not in starts or b not in ends:
            out.append(_f("⛔", "W1", f"블록 {b} 표시를 PDF 에서 못 찾음(잘림?)"))
        elif starts[b] != ends[b] and pack["blocks"][b - 1]["kind"] == "concept" and LAYOUT == "raid":
            continue   # 레이드 v2: STEP 이 그 몬스터 앞에 하나씩 흩어져 있어 쪽을 넘는 게 정상(STEP 칸 하나는 쪽을 안 넘음)
        elif starts[b] != ends[b]:
            head = re.sub(r"^\s*\d+\s*/\s*\d+\s*", "", pages[starts[b]])
            if head.lstrip().startswith(f"⟦b{b}⟧"):   # 쪽 맨 위에서 시작했는데도 넘침 = 한 쪽보다 긴 블록
                out.append(_f("⚠", "W1", f"블록 {b}({pack['blocks'][b - 1]['kind']}) 가 한 쪽보다 길어 쪽 {starts[b] + 1}→{ends[b] + 1} 로 이어짐"))
                continue
            out.append(_f("⛔", "W1", f"블록 {b}({pack['blocks'][b - 1]['kind']}) 가 쪽 {starts[b] + 1}→{ends[b] + 1} 로 넘어감"))
    info["blocks"] = nblk
    # W2 찍힌 글 = 원본 판 0 글 (글자가 빠지거나 깨지지 않음)
    full = _squash("".join(re.sub(r"⟦/?b\d+⟧", "", t) for t in pages))
    full = full.replace("‑", "-")
    miss = 0
    for p in printed:
        want = _squash(re.sub(r"\d\u0307", "", str(p["text"] or "")))  # 점 찍은 숫자는 PDF 글 순서에서 따로 빠짐
        want = re.sub(r"\[\[(.*?)\]\]", lambda m: re.sub(r"[,;]", "", m.group(1)), want)   # 행렬은 표로 그림
        want = want.replace("**", "")
        want = "".join(texfmt.SUPMAP.get(ch, ch) for ch in want)   # 지수는 <sup> 보통 글자로 찍힘
        if want and want not in full and "/" in want:
            # 쌓은 분수: PDF 글 순서에서 분자 · 분모가 따로 빠짐 → 분수 밖 글 조각과 분자 · 분모가 모두 있으면 통과
            def pieces(nodes):
                for n in nodes:
                    if isinstance(n, str): yield n
                    else: yield from pieces(n[1]); yield from pieces(n[2])
            raw = texfmt._fact(plain(re.sub(r"\d\u0307", "", str(p["text"] or ""))))   # 계승 나눗셈도 쌓음
            ps = ["".join(texfmt.SUPMAP.get(ch, ch) for ch in re.sub(r"\s+", "", x).strip("(){}")) for x in pieces(mathfmt.parse(raw))]
            if all(x in full for x in ps if x):
                continue
        if want and want not in full:
            # 그림 · 행렬 · 위첨자 줄바꿈 등으로 이어지지 않을 때: 70% 앞부분이라도
            head = want[: max(8, int(len(want) * .7))]
            if head not in full:
                miss += 1
                if miss <= 6:
                    out.append(_f("⛔", "W2", f"{p['id']}: 학습지 PDF 에서 글을 못 찾음 「{p['text'][:40]}」"))
    if miss > 6:
        out.append(_f("⛔", "W2", f"…그 밖 {miss - 6}곳"))
    info["printed"] = len(printed)
    # W3 칸 자르기 글자 정확히 한 번
    txt = "".join(pages)
    labels = [g["label"] for g in pack["groups"]]
    if pack["boss"]:
        labels.append("형성평가")
    if pack["recall"]:
        labels.append("전시 확인")
    for lb in labels:
        n = len(re.findall(re.escape(lb) + r"(?!\d)", txt))
        if n != 1:
            out.append(_f("⛔", "W3", f"칸 자르기 글자 「{lb}」 가 {n}번 나옴(정확히 1번)"))
    return out, info


def check_answers(pdf_path: str, pack: dict) -> list[dict]:
    import fitz
    out = []
    txt = "".join(p.get_text() for p in fitz.open(pdf_path))
    for g in pack["groups"]:
        if g["label"] not in txt:
            out.append(_f("⛔", "W5", f"정답 별책에 「{g['label']}」 없음"))
    for i, b in enumerate(pack["boss"], 1):
        if f"형성평가 {i}." not in txt or b["id"].split("-")[-1] not in txt:
            out.append(_f("⛔", "W5", f"정답 별책에 형성평가 {i} ({b['id']}) 없음"))
        if b["link_txt"] and b["link_txt"].split(" · ")[0].split("(")[0].strip() not in txt:
            out.append(_f("⛔", "W5", f"형성평가 {i} 이어진 문제 표시 없음"))
    return out


def check_app(app: dict, pack: dict) -> list[dict]:
    """W4: 차시 팩 지침 §7 검사 중 기계로 볼 수 있는 것 + W7 머리."""
    out = []
    if app.get("schema") != "moduui-dungeon.pack/1.0":
        out.append(_f("⛔", "W7", "팩 schema 판 번호 없음"))
    if not re.fullmatch(r"[a-z0-9-]+", app.get("id", "")):
        out.append(_f("⛔", "W7", f"팩 id 「{app.get('id')}」 는 영어 소문자 · 숫자 · - 만"))
    steps = app["steps"]
    mons = app["mons"]
    cids = {s["id"] for s in steps if s["kind"] == "concept"}
    for s in steps:
        if s["kind"] == "monster" and s["id"] not in mons:
            out.append(_f("⛔", "W4", f"검사 5: steps {s['id']} 에 mons 없음"))
    bs = [s for s in steps if s["kind"] == "boss"]
    if app.get("boss"):
        if len(bs) != 1 or steps[-1]["kind"] != "boss":
            out.append(_f("⛔", "W4", "검사 5: boss 단계가 맨 끝에 하나가 아님"))
        b = app["boss"]
        if not (isinstance(b["items"], int) and isinstance(b["hpItems"], int)):
            out.append(_f("⛔", "W4", "검사 2: items · hpItems 는 숫자"))
        if b["items"] != len(b["vers"][0]) or b["items"] != len(b["tags"]) or b["items"] != len(b["links"]):
            out.append(_f("⛔", "W4", "검사 1 · 16: items = 판 0 문항 수 = tags = links"))
        if not 1 <= b["hpItems"] <= b["items"]:
            out.append(_f("⛔", "W4", "검사 2: 1 ≤ hpItems ≤ items"))
        for t in b["tags"]:
            if t not in cids:
                out.append(_f("⛔", "W4", f"검사 6: boss tag {t} 가 concept 단계에 없음"))
        for l in b["links"]:
            if l and l not in mons:
                out.append(_f("⛔", "W4", f"검사 16: links {l} 가 mons 에 없음"))
        # 검사 15: 첫 시도 = 학습지 판 0 (같은 원본 문항 · 같은 글)
        for it, bi in zip(b["vers"][0], pack["boss"]):
            if it.get("id") != bi["id"] or it.get("v") != 0 or it["q"] != bi["b"]["vers"][0].get("q"):
                out.append(_f("⛔", "W4", f"검사 15: 보스 첫 시도 {bi['id']} 가 학습지 판 0 과 다름"))
        for vi, row in enumerate(b["vers"]):
            if len(row) != b["items"]:
                out.append(_f("⛔", "W4", f"보스 판 {vi} 문항 수 {len(row)} ≠ {b['items']}"))
    # 검사 7 · 14(지침) · V4: 판마다 type 같음 · 보기 번호
    def scan(items, where):
        for it in items:
            t = it["type"]
            if t not in ("choice", "multi", "ox", "number", "blanks", "text"):
                out.append(_f("⛔", "W4", f"{where}: 앱이 모르는 type {t}"))
            if t == "choice":
                if not it["a"].isdigit() or not 0 <= int(it["a"]) < len(it["ch"]):
                    out.append(_f("⛔", "W4", f"검사 7: {where} {it.get('id')} 판 {it.get('v')} 정답 번호 범위 밖"))
            elif it["ch"]:
                out.append(_f("⛔", "W4", f"검사 7: {where} choice 아닌데 ch 있음"))
            if t == "number" and not re.fullmatch(r"-?\d+", it["a"]):
                out.append(_f("⛔", "W4", f"{where} {it.get('id')} number 답 「{it['a']}」"))
            if not str(it.get("sol", "")).strip() and t != "blanks" and not it.get("label"):
                out.append(_f("⚠", "W4", f"{where} {it.get('id')} 판 {it.get('v')} sol 없음"))
            if len(str(it.get("sol", ""))) > 90:
                out.append(_f("ℹ", "W4", f"{where} {it.get('id')} 판 {it.get('v')} sol {len(it['sol'])}자(90자 권장)"))
    from .apppack import APP_RD_THEMES, APP_THEMES
    th = app.get("theme", "")
    if th and th not in APP_THEMES and not (APP_RD_THEMES and re.fullmatch(r"rd-d(0[1-9]|1[0-2])", th)):
        out.append(_f("⛔", "W4", f"배경 theme 「{th}」 를 앱 팩 검사가 모름(도감에 없음)"))
    for mid, m in mons.items():
        if m.get("chain"):
            if not any(it.get("say") or it.get("why") for row in m["vers"] for it in row):
                out.append(_f("⚠", "W4", f"{mid} 몬스터 무리인데 나의 풀이(say) · 근거 줄(why) 없음"))
        types0 = [it["type"] for it in m["vers"][0]]
        for vi, row in enumerate(m["vers"]):
            scan(row, mid)
            if [it["type"] for it in row] != types0:
                out.append(_f("⛔", "W4", f"지침 §14: {mid} 판 {vi} type 이 판 0 과 다름"))
        if not m.get("sprite"):
            out.append(_f("⛔", "W4", f"{mid} sprite 빔(조립기는 늘 채움 · 5-4 ①)"))
    if app.get("boss"):
        for vi, row in enumerate(app["boss"]["vers"]):
            scan(row, "boss")
    return out


def check_sizes(app: dict, prev_counts: dict | None) -> tuple[list[dict], dict]:
    """W6: 같은 팩의 지난 결과보다 칸이 줄면 경고."""
    cnt = {
        "steps": len(app["steps"]), "mons": len(app["mons"]),
        "vers": sum(len(m["vers"]) for m in app["mons"].values()),
        "boss_items": app["boss"]["items"] if app.get("boss") else 0,
        "check": sum(1 for s in app["steps"] if s.get("check")),
        "keys": len(app.get("keys", [])), "ox": len(app.get("ox", [])),
        "think": sum(1 for m in app["mons"].values() for row in m["vers"] for it in row if it.get("think")),
    }
    out = []
    if prev_counts:
        for k, v in prev_counts.items():
            if cnt.get(k, 0) < v:
                out.append(_f("⚠", "W6", f"지난 결과보다 {k} 가 줄었음 {v} → {cnt.get(k, 0)}"))
    return out, cnt


def write_zip(zip_path: str, files: dict[str, str]) -> list[dict]:
    out = []
    for name in files:
        if not re.fullmatch(r"[A-Za-z0-9._-]+", name):
            out.append(_f("⛔", "W7", f"zip 안 파일 이름 「{name}」 는 영어 · 숫자만"))
    if any(f["level"] == "⛔" for f in out):
        return out
    with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as z:
        for name, path in files.items():
            z.write(path, name)
    return out
