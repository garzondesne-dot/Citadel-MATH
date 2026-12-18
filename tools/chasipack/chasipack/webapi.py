"""웹 화면(브라우저 · Pyodide)에서 부르는 입구 — make.make 와 같은 1 ~ 7단계를 파일 없이 돌림.

PDF 를 찍지 않으므로 만든 뒤 검사 W 중 PDF 가 필요한 W1 · W2 · W3 · W5 는 빼고,
앱 팩 검사 W4 · W6 · W7 은 그대로 돌림. 인쇄 PDF 와 그 검사는 채팅 명령 버전(make.py)이 맡음.
"""
from __future__ import annotations

import datetime as dt
import json
import os
import re

from . import apppack, assemble, checks, command, dungeon, render, source
from .make import TOOL_VERSION, report_md
from .pdf import check_app, check_sizes

_STORE = {}


def store(root: str):
    key = (root, tuple(sorted(os.listdir(root))))
    if key not in _STORE:
        _STORE.clear()
        _STORE[key] = source.load(root)
    return _STORE[key]


def reset() -> None:
    """웹이 /src 에 방을 더 받았을 때 창고를 다시 읽게 함."""
    _STORE.clear()


def _hrs(st, rid: str) -> int:
    """이 방을 다 넣을 때 몇 시간이 드는지(12-18 카드 A: 화면 기본 시간 수)."""
    if st.is_castle(rid):
        return 1
    try:
        return assemble.auto_hours(st, command.parse(rid, st))
    except Exception:
        return 2


def rooms_index(root: str) -> str:
    """화면에 보일 방 목록(몬스터 · 문항 요약)."""
    st = store(root)
    out = []
    for rid in st.order:
        r = st.rooms[rid]
        mons = {}
        base = set(assemble.base_path(r))
        yj = assemble.yuje_ids(r)
        core = assemble.core_ids(r)
        for p in r["problems"]:
            if p.get("sec") == "extra":
                continue
            k = p.get("mon") or 0
            m = mons.setdefault(k, {"no": k, "sec": p.get("sec"), "form": p.get("form", ""), "items": []})
            m["items"].append({"id": p["id"], "lv": p.get("lv", ""), "tag": p.get("tag", ""), "pb": p["id"] in base, "opt": p["id"] in yj, "core": p["id"] in core,
                               "q": checks.print_text(p)[:90], "qh": _qh(checks.print_text(p))})
        out.append({"id": rid, "title": r.get("title", ""), "castle": st.is_castle(rid),
                    "mons": [mons[k] for k in sorted(mons)],
                    "extra": [p["id"] for p in r["problems"] if p.get("sec") == "extra"],
                    "est": (r.get("time") or {}).get("est"), "hrs": _hrs(st, rid)})
    return json.dumps(out, ensure_ascii=False)


def run(text: str, root: str, history_json: str = "{}") -> str:
    now = dt.datetime.now()
    st = store(root)
    history = json.loads(history_json or "{}")
    sel = command.parse(text, st)
    pack = assemble.build(st, sel)
    if pack.get("rooms"):
        used = {}
        for h in history.values():
            if h.get("dungeon"):
                used[h["dungeon"]] = used.get(h["dungeon"], 0) + 1
        avoid = history.get(pack.get("prev") or "", {}).get("dungeon")
        d, how = dungeon.choose(sel.dungeon, sel.seed, used, avoid)
        pack["dungeon"] = dungeon.place(pack, d, how, sel.seed)
        floors = sorted({"-".join(r.split("-")[:2]) for r in pack["rooms"]})
        pack["src"] = {f: {"folder": st.floors[f].folder, "file": st.floors[f].file,
                           "sha256": st.floors[f].sha256} for f in floors}
        ids = set(pack["chosen"]) | {b["id"] for b in pack["boss"]}
        pack["traps"] = [t for r in pack["rooms"] for t in st.rooms[r].get("traps", [])
                         if re.search(r"-T\d+$", t["id"]) and set(t.get("items", [])) & ids]
    findings = checks.run(st, pack, history)
    blocked = any(f["level"] == "⛔" for f in findings)
    warned = any(f["level"] == "⚠" for f in findings)
    status = "blocked" if blocked else ("need_ok" if warned and not sel.go_on else "done")
    record = {"command": text, "selection": sel.to_dict(), "picked": ", ".join(pack.get("chosen", [])),
              "made_at": now.isoformat(timespec="seconds"), "tool": TOOL_VERSION + " · 웹", "go_on": sel.go_on,
              "sources": pack.get("src", {}), "rooms": pack.get("rooms", [])}
    res = {"status": status, "id": pack.get("id"), "rooms": pack.get("rooms", [])}
    # 멈춰도 미리보기는 보여 줌(⛔ 는 받기 버튼만 막음)
    if pack.get("rooms"):
        ws, printed = render.worksheet(pack, None)
        res["worksheet"] = ws
        res["answers"] = render.answers(pack, None)
        app = apppack.build(pack, st)
        app["made"] = {"at": record["made_at"], "tool": record["tool"], "command": text}
        findings += check_app(app, pack)
        w6, counts = check_sizes(app, history.get(pack["rooms"][0], {}).get("counts") if len(pack["rooms"]) == 1 else None)
        findings += w6
        findings.append({"level": "ℹ", "code": "W", "where": "",
                         "msg": "PDF 검사(W1 글꼴 · W2 찍힌 글 · W3 칸 번호 · W5 정답)는 채팅 명령 버전에서 PDF 를 찍을 때 돌림"})
        res["app"] = json.dumps(app, ensure_ascii=False, indent=1)
        res["teacher"] = render.teacher(pack, findings, record, None)
        if any(f["level"] == "⛔" and f["code"].startswith("W") for f in findings):
            status = "failed"
        res["summary"] = {"title": pack["title"], "est": pack["est"], "target": pack["target"],
                          "minutes": pack["minutes"], "formula": pack["formula"],
                          "dungeon": pack["dungeon"]["name"], "how": pack["dungeon"]["how"],
                          "boss": [b["id"].split("-")[-1] + ("⭐" if b["b"].get("must") else "") + ("❤" if b["hp"] else "+")
                                   for b in pack["boss"]],
                          "chosen": [x.split("-")[-1] for x in pack["chosen"]]}
        res["map"] = dungeon_map(pack, st)
        res["counts"] = counts
        res["dungeon_id"] = pack["dungeon"]["id"]
        res["seed"] = sel.seed
    res["status"] = status
    record["status"] = status
    record["findings"] = findings
    res["findings"] = findings
    res["report"] = report_md(pack, sel, findings, status, {}, {})
    return json.dumps(res, ensure_ascii=False)


def dungeon_map(pack: dict, st) -> dict:
    """화면 「던전」 칸: 학생이 이 차시에서 만나는 길(학습지와 같은 pack 에서 그림)."""
    img = (lambda i: render.SPRITE_URL(i) if render.SPRITE_URL and i else "")
    d = pack["dungeon"]
    prev = pack.get("prev")
    groups = []
    for g in pack.get("groups", []):
        pr = g.get("print") or {}
        groups.append({"label": g.get("label", ""), "name": g.get("mon_name", ""), "img": img(pr),
                       "hue": pr.get("hue", 0), "layer": g.get("layer", "base"), "wave": bool(g.get("wave")),
                       "kind": g.get("kind", ""), "form": g.get("form", ""),
                       "ids": [p["id"] for p in g.get("items", [])],
                       "zone": g.get("zone", ""), "locked": bool(g.get("locked")), "open_no": g.get("open_no", 0)})
    return {"name": d["name"], "boss": {"name": d.get("boss_name", ""), "img": img(d.get("boss_print")),
                                        "hp": sum(1 for b in pack.get("boss", []) if b["hp"]),
                                        "more": sum(1 for b in pack.get("boss", []) if not b["hp"]),
                                        "ids": [b["id"] for b in pack.get("boss", [])]},
            "recall": bool(pack.get("recall")), "prev": st.title(prev) if prev and pack.get("recall") else "",
            "keys": len(pack.get("keys", [])),
            "concepts": [c.get("title", "") for c in pack.get("concepts", [])],
            "checks": sum(len(c.get("checks") or []) for c in pack.get("concepts", [])),
            "gate": len(pack.get("gate", [])), "groups": groups, "flow": _flow(pack), "hours": pack.get("hours"),
            "est": pack.get("est"), "target": pack.get("target"), "minutes": pack.get("minutes"),
            "castle": {k: v for k, v in (pack.get("castle") or {}).items() if k != "locked"} or None}


def _flow(pack: dict) -> list[dict]:
    """던전 칸 차례 = 학습지 블록 차례(12-17 교과서 순서): 개념 · 👩‍🏫 예제 · 몬스터."""
    gi = {id(g): i for i, g in enumerate(pack.get("groups", []))}
    out = []
    for bk in pack.get("blocks", []):
        k = bk["kind"]
        if k == "concept":
            for j, c in enumerate(bk["concepts"]):
                out.append({"t": "concept", "step": bk.get("step", 1) + j, "title": c.get("title", ""),
                            "checks": len(c.get("checks") or [])})
        elif k == "demo":
            out.append({"t": "demo", "q": bk["d"].get("q", "")})
        elif k in ("monster", "extra", "soraid") and id(bk["g"]) in gi:
            out.append({"t": "mon", "i": gi[id(bk["g"])]})
    return out


def _qh(t: str, n: int = 90) -> str:
    """목록용 한 줄: 분수를 위아래로 쌓은 HTML (길면 자름, 굵게 표시 뺌)."""
    from .render import fmt
    t = (t or "").replace("**", "")
    if len(t) > n:
        cut = t.rfind(" ", 0, n)
        t = t[:cut if cut > 40 else n] + "…"
    return fmt(t)


def lesson_info(text: str, root: str) -> str:
    """고른 차시의 🌊 파도 후보와 추천(화면 4단계)."""
    st = store(root)
    sel = command.parse(text, st)
    rooms = [r for r in sel.rooms if r in st.rooms and not st.is_castle(r)]
    if not rooms:
        return json.dumps({"cands": [], "rec": []})
    from .units import UNIT, lesson_name
    sel.wave = "auto"
    pack = assemble.build(st, sel)
    cands = []
    for c in assemble.wave_candidates(st, rooms[0]):
        p = c["p"]
        fl = "-".join(c["room"].split("-")[:2])
        lr = st.order[c["last"]]                     # 이 문항을 푸는 데 필요한 개념이 든 마지막 차시 = 해금 차시
        lfl = "-".join(lr.split("-")[:2])
        lno = [r for r in st.order if r.startswith(lfl + "-") and not st.is_castle(r)].index(lr) + 1
        cands.append({"id": c["id"], "scope": c["scope"], "lv": c["lv"], "min": c["min"],
                      "open": f"{UNIT.get(lfl, lfl).split(' · ')[0]} {lno}차시 「{lesson_name(st.title(lr))}」",
                      "unit": UNIT.get(fl, fl), "castle": c["room"].split("-")[-1],
                      "q": checks.print_text(p)[:100], "qh": _qh(checks.print_text(p))})
    try:   # 이 차시를 다 하는 데 드는 시간 수(12-18 카드 A: 화면 기본값)
        hrs = assemble.auto_hours(st, command.parse(",".join(rooms), st))
    except Exception:
        hrs = 2
    return json.dumps({"cands": cands, "rec": pack.get("wave", []), "hrs": hrs,
                       "groups": [{"label": g["label"], "wave": bool(g.get("wave"))} for g in pack.get("groups", [])]},
                      ensure_ascii=False)
