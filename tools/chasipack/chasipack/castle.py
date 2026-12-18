"""성채(중단원 · 대단원 문제)로 짜는 수업 — 12-15 선생님 결정.

성채는 도전이다. 용사가 혼자 또는 3~4명이 자기 뜻으로 골라 간다. 선생님이 쓰는 방식은 셋이고, 이야기로는 이렇게 읽힌다.
  * expedition ⚔ 다 같이 원정 = 수업에서 함께 풀기(반 전체가 한 파티)
  * quest      📜 의뢰 게시판 = 과제(혼자 또는 3~4명 파티가 받아 감 · 마감)
  * free       🗺 자유 도전   = 안내만(문만 열어 둠 · 가고 싶은 용사만)
해금은 「배운 차시」 기준 그대로: 우리 반 진도(progress) 뒤에서 배우는 개념이 든 문항도 넣을 수 있지만
학습지 · 앱에 🔒 표시만 하고, 학생 앱은 그 차시를 배우면 저절로 연다.
성채 문항 번호(C01 → 몬스터 1)는 고정 → 문항을 빼도 남은 번호가 바뀌지 않는다.
다시 만난 문항은 학생에게 숫자 바꾼 새 판이 나오므로(게임 엔진 12-15) 판이 하나뿐인 문항은 ⚠.
"""
from __future__ import annotations

import re

MODES = {
    "expedition": {"icon": "⚔", "name": "다 같이 원정", "use": "수업에서 함께 풀기", "sheet": "원정 기록지"},
    "quest": {"icon": "📜", "name": "의뢰 게시판", "use": "과제로 내기", "sheet": "의뢰서"},
    "free": {"icon": "🗺", "name": "자유 도전", "use": "안내만 하기", "sheet": "자유 도전 안내지"},
}


def show_title(t: str) -> str:
    """원고 제목의 ⛫(글꼴에 없음) → 🏰."""
    return (t or "").replace("⛫", "🏰").strip()


def unlock_room(store, p: dict) -> str | None:
    """이 문항을 풀 개념이 든 마지막 차시(= 해금 차시)."""
    ks = {"-".join(k.split("-")[:3]) for k in (p.get("k") or [])}
    ks = [k for k in ks if k in store.order]
    return max(ks, key=store.order.index) if ks else None


def scope(store, rid: str) -> str:
    """중단원 = 단원 마무리 성채, 대단원 = 그 층에 성채가 여럿일 때 마지막(층 전체) 성채."""
    fl = "-".join(rid.split("-")[:2])
    cs = [r for r in store.order if r.startswith(fl + "-") and store.is_castle(r)]
    return "대단원" if len(cs) > 1 and rid == cs[-1] else "중단원"


def build(store, sel, notes: list) -> dict:
    def note(level, code, msg):
        notes.append({"level": level, "code": code, "msg": msg})

    rid = sel.rooms[0]
    r = store.rooms[rid]
    probs = r.get("problems", [])
    ids = {p["id"] for p in probs}
    want = [x for x in sel.problems if x.startswith(rid + "-")]
    for x in sel.problems:
        if x not in ids:
            note("⛔", "V1", f"없는 성채 문항: {x}")
    pick = [p for p in probs if p["id"] in want] if want else list(probs)
    if not pick:
        note("⛔", "C1", f"{rid}: 고른 문제가 없음")
    mode = sel.castle_mode if sel.castle_mode in MODES else "expedition"
    lv = store.book_of(rid)[0]
    minutes, target = (45, 35) if lv == "M" else (50, 40)
    prog = sel.progress or None
    if prog and (prog not in store.order or store.book_of(prog) != store.book_of(rid) or store.is_castle(prog)):
        note("⛔", "C0", f"진도 {prog} 를 이 권의 차시에서 못 찾음")
        prog = None
    pos = store.order.index(prog) if prog else None
    groups, locked = [], {}
    for p in pick:
        m = re.search(r"(\d+)$", p["id"])
        num = int(m.group(1)) if m else len(groups) + 1
        ur = unlock_room(store, p)
        lk = bool(pos is not None and ur and store.order.index(ur) > pos)
        if lk:
            locked[p["id"]] = ur
        groups.append({"kind": "monster", "room": rid, "items": [p], "layer": "base", "no": num, "mid": f"m{num}",
                       "label": f"몬스터 {num}", "form": "", "kind_name": "", "lv": 2,
                       "subs": [{"p": p, "label": "", "si": 1}], "castle_no": num,
                       "locked": lk, "open": ur or "", "open_no": int(ur.split("-")[-1]) if ur else 0})
        if len(p.get("vers") or []) < 2:
            if p.get("tag") == "서술":   # 📸 서술(사진)은 원래 판 하나 — 다시 쓰면 되새김
                note("ℹ", "CS1", f"성채 {p['id'].split('-')[-1]}: 서술(사진) 문항은 판이 하나 — 이미 쓴 학생은 같은 문제를 되새김으로 다시 써요")
            else:
                note("⚠", "CS1", f"성채 {p['id'].split('-')[-1]}: 숫자 바꾼 판이 하나뿐 — 이미 깬 학생도 같은 숫자로 다시 만나요(새 판이 생기면 사라짐)")
    if locked:
        note("ℹ", "CS2", f"우리 반 진도 뒤 문항 {len(locked)}개: 학습지 · 앱에 🔒 표시만 · 학생 앱은 그 차시를 배우면 열림 "
                          f"({', '.join(k.split('-')[-1] + '→' + v.split('-')[-1] + '방' for k, v in locked.items())})")
    t_items = sum(float(p.get("min") or 1.5) for p in pick)
    est = round(3 + t_items + 5, 1)
    formula = f"입구 3 + 성채 문항 {t_items:g} + 되돌아보기 5" + ("" if mode == "expedition" else " (수업 밖에서)")
    blocks = [{"kind": "head"}, {"kind": "castle_party"}]
    blocks += [{"kind": "monster", "g": g} for g in groups]
    blocks.append({"kind": "castle_boss"})
    info = MODES[mode]
    return {
        "id": rid.lower(), "rooms": [rid], "title": show_title(r.get("title", rid)),
        "book": r.get("book", ""), "floor": r.get("floor", ""), "std": [r.get("std", "")] if r.get("std") else [],
        "goal": [], "school": lv, "minutes": minutes, "target": target, "est": est, "formula": formula,
        "concepts": [], "groups": groups, "boss": [], "recall": [], "keys": [], "ox_today": [], "gate": [],
        "ox_past": [], "prev": None, "blocks": blocks, "notes": notes, "chosen": [p["id"] for p in pick],
        "wave": [], "play": r.get("play", {}),
        "castle": {"mode": mode, **info, "scope": scope(store, rid), "progress": prog or "",
                   "progress_no": int(prog.split("-")[-1]) if prog else 0, "due": sel.due or "",
                   "locked": locked, "rule": r.get("rules", ""), "party": [1, 4] if mode != "expedition" else [0, 0],
                   "span": span(store, pick)},
    }


def span(store, pick) -> str:
    rs = sorted({u for p in pick for u in [unlock_room(store, p)] if u}, key=store.order.index)
    return f"{int(rs[0].split('-')[-1])}~{int(rs[-1].split('-')[-1])}방" if rs else ""

