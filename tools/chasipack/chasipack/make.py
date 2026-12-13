"""「만들기」 한 번 = 00-6 §4 의 1 ~ 8단계.

  1 선택 읽기 → 2 모으기 → 3 자동 보충 → 4 배치 → 5 판 펼치기
  → 6 조립 전 검사 V (⛔ 하나라도 있으면 멈춤 · ⚠ 만 있으면 「계속」 이 있어야 만듦)
  → 7 찍어 내기(학습지 · 정답 별책 · 교사용 한 장 · 앱 팩 zip) → 8 만든 뒤 검사 W
결과물은 손으로 고치지 않는다. 고칠 일이 있으면 원본을 고치고 다시 만든다.
"""
from __future__ import annotations

import datetime as dt
import json
import os
import re

from . import apppack, assemble, checks, command, dungeon, pdf, render, source

TOOL_VERSION = "chasipack 0.1 (설계도 v1.1)"


def _hist_path(out_root):
    return os.path.join(out_root, "history.json")


def load_history(out_root) -> dict:
    p = _hist_path(out_root)
    if os.path.exists(p):
        with open(p, encoding="utf-8") as f:
            return json.load(f)
    return {}


def save_history(out_root, h):
    os.makedirs(out_root, exist_ok=True)
    with open(_hist_path(out_root), "w", encoding="utf-8") as f:
        json.dump(h, f, ensure_ascii=False, indent=1)


def report_md(pack, sel, findings, status, files, info) -> str:
    L = []
    nb = sum(1 for f in findings if f["level"] == "⛔")
    nw = sum(1 for f in findings if f["level"] == "⚠")
    ni = sum(1 for f in findings if f["level"] == "ℹ")
    head = {"done": "✅ 완성 — 검사 V · W 통과", "blocked": "⛔ 만들지 않음 — 원본 · 명령에 막는 문제가 있음",
            "need_ok": "⚠ 경고가 있어 멈춤 — 확인하고 「계속」 을 붙여 다시 명령하면 만듦",
            "failed": "⛔ 만든 뒤 검사(W)에서 걸림 — 결과물은 쓰지 말 것"}[status]
    L.append(f"# 차시팩 검사 보고 — {' · '.join(pack.get('rooms') or ['?'])}\n")
    L.append(f"**{head}**  (⛔ {nb} · ⚠ {nw} · ℹ {ni})\n")
    L.append(f"- 명령: `{sel.text}`")
    if pack.get("rooms"):
        L.append(f"- 제목: {pack['title']} · 예상 {pack['est']:g}분 (권장 {pack['target']} · 수업 {pack['minutes']}분) — {pack['formula']}")
        if pack.get("dungeon"):
            L.append(f"- 던전: {pack['dungeon']['name']} ({pack['dungeon']['id']}) · {pack['dungeon']['how']}")
        L.append(f"- 고른 문항: {', '.join(x.split('-')[-1] for x in pack['chosen'])}")
        L.append(f"- 보스: {', '.join(b['id'].split('-')[-1] + ('⭐' if b['b'].get('must') else '') + ('❤' if b['hp'] else '+') for b in pack['boss'])}")
        boxes = [k for k, v in sel.boxes.items() if v]
        L.append(f"- 상자: {', '.join(boxes)}")
    if info:
        L.append(f"- 학습지 {info.get('pages', '?')}쪽 · 블록 {info.get('blocks', '?')} · 찍힌 글 {info.get('printed', '?')}곳")
    if files:
        L.append("\n## 결과물\n")
        for k, v in files.items():
            L.append(f"- {k}: `{os.path.basename(v)}`")
    for lvl, name in (("⛔", "막음"), ("⚠", "경고"), ("ℹ", "알림")):
        fs = [f for f in findings if f["level"] == lvl]
        if not fs:
            continue
        L.append(f"\n## {lvl} {name} {len(fs)}\n")
        L.append("| 검사 | 곳 | 내용 |\n|---|---|---|")
        for f in fs[:200]:
            L.append(f"| {f['code']} | {f.get('where', '')} | {f['msg'].replace('|', '/')} |")
        if len(fs) > 200:
            L.append(f"| … | | 그 밖 {len(fs) - 200}개 |")
    return "\n".join(L) + "\n"


def make(text: str, src_root: str, out_root: str, font_dir: str | None = None, now: dt.datetime | None = None,
         render_pdf: bool = True) -> dict:
    now = now or dt.datetime.now()
    store = source.load(src_root)
    sel = command.parse(text, store)
    pack = assemble.build(store, sel)
    history = load_history(out_root)
    files, info = {}, {}
    if pack.get("rooms"):
        used = {}
        for h in history.values():
            if h.get("dungeon"):
                used[h["dungeon"]] = used.get(h["dungeon"], 0) + 1
        avoid = history.get(pack.get("prev") or "", {}).get("dungeon")
        d, how = dungeon.choose(sel.dungeon, sel.seed, used, avoid)
        pack["dungeon"] = dungeon.place(pack, d, how, sel.seed)
        floors = sorted({"-".join(r.split("-")[:2]) for r in pack["rooms"]})
        pack["src"] = {f: {"folder": store.floors[f].folder, "file": store.floors[f].file,
                           "sha256": store.floors[f].sha256} for f in floors}
        ids = set(pack["chosen"]) | {b["id"] for b in pack["boss"]}
        pack["traps"] = [t for r in pack["rooms"] for t in store.rooms[r].get("traps", [])
                         if re.search(r"-T\d+$", t["id"]) and set(t.get("items", [])) & ids]
    findings = checks.run(store, pack, history)
    blocked = any(f["level"] == "⛔" for f in findings)
    warned = any(f["level"] == "⚠" for f in findings)
    pid = pack.get("id") or "unknown"
    folder = os.path.join(out_root, f"{now:%Y-%m-%d}-{pid}")
    os.makedirs(folder, exist_ok=True)
    record = {"command": text, "selection": sel.to_dict(), "picked": ", ".join(pack.get("chosen", [])),
              "made_at": now.isoformat(timespec="seconds"), "tool": TOOL_VERSION, "go_on": sel.go_on,
              "sources": pack.get("src", {}), "rooms": pack.get("rooms", [])}
    status = "blocked" if blocked else ("need_ok" if warned and not sel.go_on else "done")
    if status == "done" and render_pdf:
        ws_html, printed = render.worksheet(pack, font_dir)
        files["학습지"] = os.path.join(folder, f"{pid}-worksheet.pdf")
        _write(os.path.join(folder, f"{pid}-worksheet.html"), ws_html)
        pdf.print_pdf(os.path.join(folder, f"{pid}-worksheet.html"), files["학습지"])
        w, info = pdf.check_worksheet(files["학습지"], pack, printed)
        # 2쪽 넘으면 빈 칸 · 정리를 조금씩 줄여 다시 찍기(판형 규칙: 2쪽, 안 되면 3쪽 + 안내)
        def _shoot():
            h, p = render.worksheet(pack, font_dir)
            _write(os.path.join(folder, f"{pid}-worksheet.html"), h)
            pdf.print_pdf(os.path.join(folder, f"{pid}-worksheet.html"), files["학습지"])
            return pdf.check_worksheet(files["학습지"], pack, p)
        nsor = sum(1 for b in pack.get("blocks", []) if str(b.get("kind", "")).startswith("soraid"))
        bad = lambda ws: any(x["level"] == "⛔" for x in ws)
        def _fit(w, info, top):
            # 빈 칸 · 정리를 한 단계씩 줄여 다시 찍기 — 줄였더니 묶음이 쪽을 넘기면(⛔) 한 단계 앞으로
            while info.get("pages", 0) > 2 and pack.get("fit", 0) < top:
                pack["fit"] = pack.get("fit", 0) + 1
                w2, info2 = _shoot()
                if bad(w2) and not bad(w):
                    pack["fit"] -= 1
                    return _shoot()
                w, info = w2, info2
            return w, info
        if info.get("pages", 0) > 2 and render.LAYOUT == "raid":
            # 2쪽 맞추기 차례(12-14 선생님 결정 「소레이드 1개를 ⏩ 별지로」):
            # 메모 · 풀이 칸 줄이기(오늘 정리는 둠) → 소레이드를 뒤에서부터 하나씩 별지로 → 그래도 넘치면 더 줄이기
            top = len(render.FIT_CSS) - 1
            for na in range(0, nsor + 1):
                pack["annex"], pack["fit"] = na, 0
                if na:
                    w, info = _shoot()
                w, info = _fit(w, info, 2 if na < nsor else top)
                if info.get("pages", 0) <= 2 and not bad(w):
                    break
            if info.get("pages", 0) > 2 and pack.get("fit"):
                # 줄여도 2쪽이 안 되면 줄이지 않은 판으로 3쪽(판형 규칙: 넘치는 방은 3쪽 + 안내)
                keep = pack["fit"]
                pack["fit"] = 0
                w0, info0 = _shoot()
                if info0.get("pages", 9) <= 3 and not bad(w0):
                    w, info = w0, info0
                else:
                    pack["fit"] = keep
                    w, info = _shoot()
        if info.get("pages", 0) == 3:
            w.append({"level": "ℹ", "code": "W1", "msg": "3쪽 — 넘치는 방(판형 규칙: 3쪽 허용 · 안내)", "where": ""})
        if pack.get("annex"):
            w.append({"level": "ℹ", "code": "W1", "msg": f"소레이드 {pack['annex']}개 ⏩ 별지로(본지 {info.get('pages')}쪽 + 별지 {info.get('annex', 0)}쪽)", "where": ""})
        if pack.get("fit"):
            w.append({"level": "ℹ", "code": "W1", "msg": f"2쪽 맞추기 {pack['fit']}단계 적용(메모 · 풀이 칸 줄임{' · 오늘 정리 뺌' if pack['fit'] >= 3 else ''})", "where": ""})
        findings += w
        an_html = render.answers(pack, font_dir)
        _write(os.path.join(folder, f"{pid}-answers.html"), an_html)
        files["정답 별책"] = os.path.join(folder, f"{pid}-answers.pdf")
        pdf.print_pdf(os.path.join(folder, f"{pid}-answers.html"), files["정답 별책"])
        findings += pdf.check_answers(files["정답 별책"], pack)
        app = apppack.build(pack, store)
        app["made"] = {"at": record["made_at"], "tool": TOOL_VERSION, "command": text}
        findings += pdf.check_app(app, pack)
        w6, counts = pdf.check_sizes(app, history.get(pack["rooms"][0], {}).get("counts") if len(pack["rooms"]) == 1 else None)
        findings += w6
        files["앱 팩 JSON"] = os.path.join(folder, f"{pid}.json")
        _write(files["앱 팩 JSON"], json.dumps(app, ensure_ascii=False, indent=1))
        findings += pdf.write_zip(os.path.join(folder, f"{pid}-pack.zip"),
                                  {f"{pid}.json": files["앱 팩 JSON"], f"{pid}-worksheet.pdf": files["학습지"]})
        files["앱 팩 zip"] = os.path.join(folder, f"{pid}-pack.zip")
        te_html = render.teacher(pack, findings, record, font_dir)
        _write(os.path.join(folder, f"{pid}-teacher.html"), te_html)
        files["교사용 한 장"] = os.path.join(folder, f"{pid}-teacher.pdf")
        pdf.print_pdf(os.path.join(folder, f"{pid}-teacher.html"), files["교사용 한 장"])
        for k in ("worksheet", "answers", "teacher"):
            try:
                os.remove(os.path.join(folder, f"{pid}-{k}.html"))
            except OSError:
                pass
        if any(f["level"] == "⛔" and f["code"].startswith("W") for f in findings):
            status = "failed"
        elif any(f["level"] == "⚠" and f["code"].startswith("W") for f in findings) and not sel.go_on:
            status = "need_ok"
        if status == "done":
            for r in pack["rooms"]:
                history[r] = {"dungeon": pack["dungeon"]["id"], "seed": sel.seed, "at": record["made_at"],
                              "counts": counts if len(pack["rooms"]) == 1 else None, "folder": os.path.basename(folder)}
            save_history(out_root, history)
    record["status"] = status
    record["findings"] = findings
    _write(os.path.join(folder, "record.json"), json.dumps(record, ensure_ascii=False, indent=1))
    rep = report_md(pack, sel, findings, status, files, info)
    files["검사 보고"] = os.path.join(folder, "report.md")
    _write(files["검사 보고"], rep)
    return {"status": status, "folder": folder, "files": files, "findings": findings, "pack": pack, "info": info}


def _write(path, text):
    with open(path, "w", encoding="utf-8") as f:
        f.write(text)
