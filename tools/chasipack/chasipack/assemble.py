"""② 조립기 — 선택 읽기 → 모으기 → 자동 보충 → 배치 (00-6 §4 1~5단계).

여기서는 아무것도 고치지 않는다. 원본 글자 · 숫자 · 정답은 그대로 옮기고,
고를 수 없는 것은 notes 에 '없음'으로 적는다(FT2).
"""
from __future__ import annotations

import hashlib
import re

from .command import Selection
from .source import Store
from .checks import print_text

LV_SCORE = {"🌱": 1, "⚔": 2, "🔥": 3}
CIRCLED = "①②③④⑤⑥⑦⑧⑨⑩"



def MURI(t: str) -> str:
    """보이는 이름(12-15 선생님): 서술 단계 문제 「소레이드」 → 「몬스터 무리」(JSON 키 · sec 값은 그대로)."""
    return (t or "").replace("소레이드", "몬스터 무리")

def _fno(fid: str) -> int:
    m = re.search(r"-F(\d+)$", fid)
    return int(m.group(1)) if m else 99


def _rng(seed: int, *salt) -> int:
    h = hashlib.md5(("|".join(map(str, (seed,) + salt))).encode()).hexdigest()
    return int(h[:8], 16)


def _pick_ox(oxs: list[dict], n: int, seed: int, salt: str, prefer_k: set[str]) -> list[dict]:
    """⭕ : ✕ 균형(한 개 차이까지) · 이번 개념 먼저 · 씨앗으로 같은 결과."""
    if not oxs:
        return []
    ranked = sorted(oxs, key=lambda o: (o.get("k") not in prefer_k, _rng(seed, salt, o["id"])))
    t = [o for o in ranked if o["a"] is True]
    f = [o for o in ranked if o["a"] is False]
    want_t = (n + 1) // 2 if _rng(seed, salt, "tf") % 2 else n // 2
    want_t = min(want_t, len(t))
    want_f = min(n - want_t, len(f))
    want_t = min(n - want_f, len(t))
    chosen = set(o["id"] for o in t[:want_t] + f[:want_f])
    return [o for o in oxs if o["id"] in chosen]   # 원래 순서 유지


def base_path(room: dict) -> list[str]:
    """🌱 본 던전 문항 = 원본 path.items. 없으면 게임과 같게 몬스터마다 ⚔ 하나(없으면 첫 문항)."""
    p = (room.get("path") or {}).get("items")
    if p:
        return list(p)
    by: dict = {}
    for q in room.get("problems", []):
        if q.get("sec") in ("m1", "m2", "m3", "m4", "m5"):
            by.setdefault(q.get("mon"), []).append(q)
    return [next((q for q in l if q.get("lv") == "⚔"), l[0])["id"] for l in by.values()]


def _new_ver(p: dict):
    """같은 수준(tier)의 다른 숫자 판. 없으면 판 1."""
    vs = p.get("vers") or []
    if len(vs) < 2:
        return None
    t0 = vs[0].get("tier")
    same = [i for i in ((p.get("tiers") or {}).get(t0) or []) if i and i < len(vs)]
    i = same[0] if same else 1
    v = vs[i]
    return v if v.get("q") and v.get("q") != vs[0].get("q") else None


def gate_items(base_groups: list[dict]) -> list[dict]:
    """🚪 확인의 문: 🌱 본문 문항 2개를 새 숫자로 한 번 더(뒤 몬스터부터, 몬스터마다 하나)."""
    out = []
    for g in reversed(base_groups):
        if g["kind"] == "soraid":
            continue
        for s in g["subs"]:
            p = s["p"]
            if p.get("type") in ("ox",):
                continue
            v = _new_ver(p)
            if v:
                out.append({"p": p, "v": v, "from": g["label"] + s["label"]})
                break
        if len(out) == 2:
            break
    return out[::-1]


def _split_recall(q: str) -> list[str]:
    parts = re.split(r"(?=[①②③④⑤])", q or "")
    return [p.strip() for p in parts if p.strip()]


def _common_instr(texts: list[str]) -> str:
    """같은 몬스터 소문항들이 같이 시작하는 지시문(문장 끝까지)."""
    if len(texts) < 2:
        return ""
    pre = texts[0]
    for t in texts[1:]:
        k = 0
        while k < min(len(pre), len(t)) and pre[k] == t[k]:
            k += 1
        pre = pre[:k]
    m = None
    for m in re.finditer(r"[.?:](?:\s|$)", pre):
        pass
    if not m:
        return ""
    cut = pre[: m.end()].strip()
    # 지시문만 남고 문제 몸통이 빈 소문항이 생기면 나누지 않음
    if any(len(t[len(cut):].strip()) == 0 for t in texts):
        return ""
    return cut


LV_RANK = {"🔥": 3, "⚔": 2, "🌱": 1}


def yuje_ids(room: dict) -> set[str]:
    """12-14 에 더한 ⏩ 유제 = 원본 문제 목록 끝(몬스터 무리 · 도전 뒤)에 붙은 opt 문항.
    (몬스터 사이에 원래 있던 ⏩ 선택 문항은 예전처럼 기본으로 넣음)"""
    out, tail = set(), False
    for p in room.get("problems", []):
        if p.get("sec") in ("soraid", "extra"):
            tail = True
        elif tail and p.get("opt"):
            out.add(p["id"])
    return out


# 12-18 실제 수업 시간 식(선생님: 「한 차시에 할 양이 아님」). 원고 time.formula(개념+OX 3분 · 예제 1분 · ⏩선택 0분)는
# 12-17 「모두 다 같이」 뒤로 너무 적게 셈 → 수업에서 걸리는 분으로 다시 잡음. 3월 실제 수업 기록으로 맞출 값(추정).
T = {"entry": 3, "recall": 2, "concept": 7, "demo": 3, "item": 2, "steps": 6, "boss": 1.5, "wave": 3, "gate": 2}


def pmin(p: dict, yj: set = frozenset()) -> float:
    """문항 분: 원고 min, 0(옛 ⏩선택 · 유제 · 덤)이면 문제 2분 · 몬스터 무리(단계 풀이) 6분."""
    return float(p.get("min") or 0) or float(T["steps"] if p.get("steps") or p.get("mode") == "steps" else T["item"])


def core_ids(room: dict) -> set:
    """12-18 선생님(카드 A): 「1시간」을 고르면 핵심만 = 몬스터마다 첫 문제(유제 · 몬스터 무리 · 덤 빼고). 나머지는 ＋로."""
    yj, seen, out = yuje_ids(room), set(), set()
    for p in room.get("problems", []):
        sec = p.get("sec")
        if sec in ("m1", "m2", "m3", "m4", "m5") and p["id"] not in yj and (sec, p.get("mon")) not in seen:
            seen.add((sec, p.get("mon"))); out.add(p["id"])
    return out


def auto_hours(store: Store, sel: Selection) -> int:
    """시간 수 자동: 다 넣고 한 시간에 들어가면 1, 아니면 시간마다 예상 분이 수업 분 안에 드는 가장 적은 시간(최대 3)."""
    import copy
    for h in (1, 2, 3):
        ests, mins = [], 50
        for k in range(1, h + 1):
            s2 = copy.deepcopy(sel); s2.hours, s2.hour, s2.auto = h, k, True
            if not s2.opt_set:
                s2.with_opt = h > 1
            p = build(store, s2)
            ests.append(p.get("est", 0)); mins = p.get("minutes", 50)
        if max(ests) <= mins:
            return h
    return 3


def split_hours(groups: list[dict], concepts: list[dict], hours: int, frame: str,
                demo_keys: set = frozenset(), head: float = 0.0, tail: float = 0.0) -> dict:
    """원고 순서의 몬스터 묶음을 hours 시간으로 이어서 자름(순서는 그대로).
    frame concept(개념 나눠 가기, 추천) = 시간마다 걸리는 분이 고르게 · 개념이 바뀌는 자리에서 자르기를 더 좋아함.
    frame rush(진도 먼저, 문제 몰아) = 1시간째에 모든 개념과 개념마다 첫 몬스터 · 나머지는 뒤 시간에 고르게."""
    cidx = {c["id"]: i for i, c in enumerate(concepts)}
    anc, cur = [], 0
    for g in groups:
        ks = [cidx[k] for p in g["items"] for k in (p.get("k") or []) if k in cidx]
        cur = max(cur, max(ks)) if ks else cur
        anc.append(cur)
    mins, seen_d = [], set()
    for g in groups:      # 문항 분 + 그 꼴 첫 묶음 앞 👩‍🏫 예제
        k = (g.get("room"), g.get("mon_src"))
        d = T["demo"] if g["kind"] == "monster" and k in demo_keys and k not in seen_d else 0
        seen_d.add(k)
        mins.append(sum(pmin(p) for p in g["items"]) + d)
    n = len(groups)
    if frame == "rush":
        first = [i for i in range(n) if i == 0 or anc[i] != anc[i - 1]]
        rest = [i for i in range(n) if i not in first]
        parts = [first] + [rest[k * len(rest) // (hours - 1):(k + 1) * len(rest) // (hours - 1)] for k in range(hours - 1)]
        cons = [set(c["id"] for c in concepts)] + [set() for _ in range(hours - 1)]
    else:
        def cost(a, b):          # groups a..b-1 한 시간: 문항 분 + 새 개념 분
            new = max(anc[a:b]) - (anc[a - 1] if a else -1)     # 이 시간에 처음 나오는 개념 수(앞 묶음 뒤 ~ 이 시간 끝)
            return sum(mins[a:b]) + T["concept"] * max(new, 0) + (head if a == 0 else 0) + (tail if b == n else 0)
        best = None
        import itertools
        for cuts in itertools.combinations(range(1, n), hours - 1):
            bounds = (0,) + cuts + (n,)
            m = max(cost(bounds[k], bounds[k + 1]) for k in range(hours))
            pen = sum(1 for c in cuts if anc[c] == anc[c - 1])   # 개념 한가운데서 자르면 감점
            key = (m + 3 * pen, cuts)
            if best is None or key < best:
                best = key
        if best is None:          # 묶음이 시간보다 적음 → 한 묶음씩, 남는 시간은 빈 시간
            cuts = tuple(range(1, n)) + (n,) * (hours - n)
        else:
            cuts = best[1]
        bounds = (0,) + tuple(cuts) + (n,)
        parts = [list(range(bounds[k], bounds[k + 1])) for k in range(hours)]
        cons, seen = [], set()
        for pt in parts:
            got = {concepts[j]["id"] for i in pt for j in range(anc[i] + 1) if concepts[j]["id"] not in seen}
            seen |= got
            cons.append(got)
        cons[-1] |= {c["id"] for c in concepts} - seen
    summary = [{"monsters": len(pt), "minutes": round(sum(mins[i] for i in pt), 1),
                "ids": [p["id"] for i in pt for p in groups[i]["items"] if not groups[i].get("wave")],
                "concepts": [c["title"].split(" — ")[0] for c in concepts if c["id"] in cons[k]]} for k, pt in enumerate(parts)]
    return {"groups": parts, "concepts": cons, "summary": summary}


def wave_candidates(store: Store, first: str) -> list[dict]:
    """🌊 파도 후보 = 같은 권 성채(단원평가) 문항 중 개념이 모두 오늘 방보다 앞 방인 것.
    scope: 「중단원」= 같은 층 성채 · 「대단원」= 앞 층 성채. 🌱 은 파도로 쓰지 않음(어려운 문제를 끼우는 칸)."""
    book = store.book_of(first)
    fl = "-".join(first.split("-")[:2])
    pos = store.order.index(first)
    out = []
    for rid in store.order:
        if store.book_of(rid) != book or not store.is_castle(rid) or rid not in store.rooms:
            continue                                  # 웹(서버판)은 후보가 있는 성채만 받음
        for p in store.rooms[rid].get("problems", []):
            if p.get("lv") == "🌱":
                continue
            ks = p.get("k") or []
            krooms = {"-".join(k.split("-")[:3]) for k in ks}
            if not krooms or any(kr not in store.order or store.order.index(kr) >= pos for kr in krooms):
                continue
            last = max(store.order.index(kr) for kr in krooms)
            out.append({"id": p["id"], "room": rid, "p": p, "lv": p.get("lv", ""),
                        "min": float(p.get("min") or 1.5), "last": last,
                        "scope": "중단원" if rid.startswith(fl + "-") else "대단원"})
    return out


def wave_recommend(cands: list[dict], budget: float) -> list[str]:
    """추천 배치: 중단원 1 + 대단원 1 (없으면 있는 쪽에서 2). 어려운 것 · 최근에 배운 것 먼저, 남은 시간 안에서."""
    key = lambda c: (-LV_RANK.get(c["lv"], 2), -c["last"], c["id"])
    mid = sorted([c for c in cands if c["scope"] == "중단원"], key=key)
    big = sorted([c for c in cands if c["scope"] == "대단원"], key=key)
    order = ([mid[0]] if mid else []) + ([big[0]] if big else []) + mid[1:] + big[1:]
    pick, used = [], 0.0
    for c in order:
        if len(pick) >= 2:
            break
        if used + c["min"] <= budget:
            pick.append(c["id"]); used += c["min"]
    return pick


def build(store: Store, sel: Selection) -> dict:
    notes: list[dict] = []      # 조립 중 생긴 ⛔ · ⚠ · ℹ (검사 보고에 합침)
    auto = getattr(sel, "auto", False)
    if sel.hours == 0:          # 시간 수 자동(12-18 카드 A)
        import copy
        sel = copy.deepcopy(sel)
        sel.hours = auto_hours(store, sel) if not store.is_castle(sel.rooms[0] if sel.rooms else "") else 1
        sel.auto = auto = True
        if not sel.opt_set:
            sel.with_opt = sel.hours > 1
    core_only = sel.hours == 1 and not auto     # 「1시간」을 고르면 핵심만

    def note(level, code, msg):
        notes.append({"level": level, "code": code, "msg": msg})

    for u in sel.unknown:
        note("⛔", "C0", f"명령에서 못 읽은 말: 「{u}」 — 잘못 읽은 채로 만들지 않음")
    cs = [r for r in sel.rooms if r in store.rooms and store.is_castle(r)]
    if cs:   # 🏰 성채로 짜는 수업(12-15): 성채 하나만 · 차시와 섞지 않음
        if len(sel.rooms) == 1:
            from . import castle
            return castle.build(store, sel, notes)
        note("⛔", "C0", f"성채 {', '.join(cs)} 는 차시와 섞지 않고 하나씩 따로 만들어요")
    rooms = []
    for rid in sel.rooms:
        if rid not in store.rooms:
            note("⛔", "C0", f"없는 방: {rid}")
        elif store.is_castle(rid):
            pass
        else:
            rooms.append(rid)
    if not rooms:
        note("⛔", "C0", "만들 방이 없음")
        return {"notes": notes, "rooms": [], "blocks": []}
    books = {store.book_of(r) for r in rooms}
    if len(books) > 1:
        note("⛔", "C0", f"한 팩에 권이 여럿: {sorted(books)}")
    # 이어진 방인지
    for a, b in zip(rooms, rooms[1:]):
        if store.next_room(a) != b:
            note("⚠", "C0", f"{a} 다음이 {b} 가 아님(이어진 방 아님)")

    # ── 1 · 2 문제 고르기 ──
    explicit: dict[str, list[str]] = {}
    for tok in sel.problems:
        if tok.count("-") >= 3:
            rid = "-".join(tok.split("-")[:3])
            explicit.setdefault(rid, []).append(tok)
        elif len(rooms) == 1:
            explicit.setdefault(rooms[0], []).append(f"{rooms[0]}-{tok}")
        else:
            note("⛔", "C0", f"방이 여럿이라 「{tok}」 가 어느 방인지 모름 → M1-1-02-{tok} 처럼 쓰기")
    for rid in explicit:
        if rid not in rooms:
            note("⛔", "C0", f"고른 문항 방 {rid} 가 범위 밖")

    path_ids = set()                 # 🌱 공통 본 던전(앱 · 게임 기본 길) — 12-14 선생님 결정 「위로 쌓는 층」
    for rid in rooms:
        path_ids.update(base_path(store.rooms[rid]))

    chosen: list[dict] = []          # 원고 순서 유지
    for rid in rooms:
        r = store.rooms[rid]
        probs = r.get("problems", [])
        ids = {p["id"] for p in probs}
        if rid in explicit:
            for iid in explicit[rid]:
                if iid not in ids:
                    note("⛔", "V1", f"없는 문항: {iid}")
            pick = [p for p in probs if p["id"] in explicit[rid]]
        else:
            pick = []
            yj = yuje_ids(r)
            core = core_ids(r) if core_only and not sel.with_opt else None
            for p in probs:
                sec = p.get("sec")
                if sec in ("m1", "m2", "m3", "m4", "m5"):
                    if sel.monsters and p.get("mon") not in sel.monsters:
                        continue
                    if p["id"] in yj and not sel.with_opt:   # ⏩ 유제: 한 시간 수업엔 기본으로 안 넣음(고르면 넣음)
                        continue
                    if core is not None and p["id"] not in core:   # 1시간 = 몬스터마다 첫 문제만
                        continue
                    pick.append(p)
                elif sec == "soraid":
                    if sel.soraid is True or (sel.soraid is None and not core_only):
                        pick.append(p)
                elif sec == "extra":
                    if sel.level == "plus" or sel.boxes.get("challenge"):
                        pick.append(p)
            if sel.level == "basic":
                drop = [p["id"] for p in pick if p.get("lv") == "🔥" and p["id"] not in path_ids]
                pick = [p for p in pick if p.get("lv") != "🔥" or p["id"] in path_ids]
                if drop:
                    note("ℹ", "C1", f"🌱 중심: 🔥 문항 뺌 {', '.join(d.split('-')[-1] for d in drop)}")
        # ⏩ 유제(opt)는 원본 끝에 모여 있음 → 교과서 순서대로 제 몬스터 마지막 문제 바로 뒤로(예제 → 문제 → 유제)
        yj2 = yuje_ids(r)
        opts = [p for p in pick if p["id"] in yj2]
        if opts:
            pick = [p for p in pick if p["id"] not in yj2]
            for p in opts:
                at = max((i for i, q in enumerate(pick) if q.get("mon") == p.get("mon") and q.get("sec") == p.get("sec")), default=None)
                pick.insert(len(pick) if at is None else at + 1, p)
        if not pick:
            note("⛔", "C1", f"{rid}: 고른 문제가 없음")
        for p in pick:
            chosen.append({"room": rid, "p": p})

    # ── 개념 ──
    cmap: dict[str, str] = {}       # K id → c1 …
    concepts = []
    used_k = set()
    for c in chosen:
        used_k.update(c["p"].get("k", []))
    for rid in rooms:
        r = store.rooms[rid]
        if not r.get("concepts"):
            note("⚠", "FT2", f"{rid}: 개념 칸 없음 → 개념 상자 없음")
        for k in r.get("concepts", []):
            if k["id"] in used_k or len(rooms) == 1:
                cid = f"c{len(concepts) + 1}"
                cmap[k["id"]] = cid
                concepts.append({"cid": cid, "room": rid, **k})

    # ── 몬스터 묶기 ──
    # 12-17 선생님 확정: 교과서(원고) 순서 그대로 · 모두 다 같이 푼다 → 층(🌱 ⚔ 🔥) 나누기 없음.
    # 구분은 「몬스터」와 「👾 몬스터 무리」만. layer 칸은 옛 화면 · 검사와 맞추려고 모두 "base".
    groups: list[dict] = []
    for c in chosen:
        p = c["p"]
        sec = p.get("sec")
        ly = "base"
        if sec == "soraid":
            groups.append({"kind": "soraid", "room": c["room"], "items": [p], "layer": ly})
        elif sec == "extra":
            if groups and groups[-1]["kind"] == "extra" and groups[-1]["room"] == c["room"]:
                groups[-1]["items"].append(p)
            else:
                groups.append({"kind": "extra", "room": c["room"], "items": [p], "layer": ly})
        else:
            key = (c["room"], p.get("mon"))
            if groups and groups[-1]["kind"] == "monster" and groups[-1]["key"] == key:
                groups[-1]["items"].append(p)
            else:
                groups.append({"kind": "monster", "room": c["room"], "key": key, "mon_src": p.get("mon"), "items": [p], "layer": ly})
    # ── 🌊 파도: 지난 단원(성채) 어려운 문제를 몬스터 사이에 끼움 ──
    waves = []
    if sel.wave != "off":
        cands = {c["id"]: c for c in wave_candidates(store, rooms[0])}
        at_of = {}
        if sel.wave == "pick":
            ids = []
            for tok in sel.wave_items:
                wid, _, at = tok.partition("@")
                if at:
                    at_of[wid] = int(at)
                if wid in cands:
                    ids.append(wid)
                else:
                    note("⛔", "C2", f"파도 문항 {wid} 는 후보가 아님(같은 권 성채 · 오늘보다 앞에서 배운 개념만)")
        else:
            lvx = store.book_of(rooms[0])[0]
            target0 = 35 if lvx == "M" else 40
            base = 3 + (2 if store.prev_room(rooms[0]) else 0) + 3 * max(1, len([k for r in rooms for k in store.rooms[r].get("concepts", [])])) \
                + 2 * len(rooms) + sum(float(c["p"].get("min") or 0) for c in chosen) + 5
            ids = wave_recommend(list(cands.values()), max(0.0, target0 + 5 - base))
            if not cands:
                note("ℹ", "C2", "🌊 파도: 앞에서 배운 단원의 성채 문제가 아직 없음(권의 첫 단원) → 파도 없이 만듦")
            elif not ids:
                note("ℹ", "C2", "🌊 파도: 남은 시간이 모자라 추천 문제를 넣지 않음 → 「파도 문항id」로 직접 고르면 넣음")
        for wid in ids:
            c = cands[wid]
            p = dict(c["p"], sec="wave")
            waves.append({"kind": "extra", "wave": True, "layer": "base", "scope": c["scope"], "room": c["room"], "items": [p],
                          "at": at_of.get(wid)})
    if waves:
        # 자리 = 몬스터 사이를 고르게 나눈 곳(1/3 · 2/3) 근처 중, 양옆이 산(소레이드 · 🔥)이 아니고 다른 파도와 붙지 않는 곳
        def hard(g):
            return g["kind"] == "soraid" or all(p.get("lv") == "🔥" for p in g["items"])
        base_groups = list(groups)
        for w in [w for w in waves if w.get("at") is not None]:      # 선생님이 정한 자리: 문제 칸 n 개 뒤
            k = max(0, min(w["at"], len(base_groups)))
            anchor = base_groups[k - 1] if k else None
            groups.insert(groups.index(anchor) + 1 if anchor else 0, w)
        for wi, w in enumerate([w for w in waves if w.get("at") is None]):
            n = len(groups)
            ideal = (n + wi) * (wi + 1) / (len(waves) + 1)
            spots = [i for i in range(1, n + 1)]
            def bad(i):
                L = groups[i - 1] if i - 1 >= 0 else None
                R = groups[i] if i < n else None
                return sum(2 for g in (L, R) if g is not None and (hard(g) or g.get("wave")))
            best = min(spots, key=lambda i: (bad(i), abs(i - ideal), i))
            groups.insert(best, w)
    # ── ⏱ 수업 짜기(12-14 결정 · 12-18 반영): 방 하나를 여러 시간으로 ──
    hours = max(1, min(3, sel.hours))
    hour = max(1, min(hours, sel.hour))
    all_concepts = list(concepts)
    for i, c in enumerate(concepts):
        c["no"] = i + 1
    plan = None
    done = {d if re.match(r"^[MC]\d-", d) else f"{rooms[0]}-{d}" for d in (getattr(sel, "done", None) or [])}
    if hours > 1 and hour > 1 and done and groups:
        # 📍 진도 모드(12-19): 앞 시간에 한 문항은 빼고, 남은 것(못 한 문제 포함)을 남은 시간으로 다시 나눔 → 지난 시간은 그대로
        pk = {p["id"]: p.get("k") or [] for r in rooms for p in store.rooms[r].get("problems", [])}
        cpos = {c["id"]: i for i, c in enumerate(concepts)}
        hit = [cpos[k] for d in done for k in pk.get(d, []) if k in cpos]
        upto = max(hit) if hit else -1
        ng = []
        last = max([i for i, g in enumerate(groups) if any(p["id"] in done for p in g["items"])], default=-1)
        for i, g in enumerate(groups):
            its = [p for p in g["items"] if p["id"] not in done]
            if its:
                if len(its) < len(g["items"]) or i < last:     # 앞 시간 몫이었는데 못 한 것
                    g = {**g, "items": its, "carry": True}
                ng.append(g)
        groups = ng
        rest = [c for i, c in enumerate(concepts) if i > upto]
        left = hours - hour + 1
        if left > 1 and groups:
            dk = {(r, d.get("mon")) for r in rooms for d in store.rooms[r].get("demos") or []}
            nb = sum(len(store.rooms[r].get("boss", {}).get("items", [])) for r in rooms) if sel.boxes.get("boss", True) else 0
            sub = split_hours(groups, rest, left, sel.frame, dk, 0.0, T["boss"] * min(nb, 6) - T["gate"])
            keep = set(sub["groups"][0])
            plan = {"summary": sub["summary"], "rest": True}
            groups = [g for i, g in enumerate(groups) if i in keep]
            concepts = [c for c in rest if c["id"] in sub["concepts"][0]]
        else:
            plan = {"summary": [{"monsters": len(groups), "minutes": 0, "ids": [p["id"] for g in groups for p in g["items"]],
                                 "concepts": [c["title"].split(" — ")[0] for c in rest]}], "rest": True}
            concepts = rest
        # 앞 시간 칸(이미 한 것)을 앞에 붙여 시간 번호를 맞춤: plan[hour-1] = 이번 시간
        plan["summary"] = [{"monsters": 0, "minutes": 0, "ids": sorted(done), "concepts": [], "done": True}] * (hour - 1) + plan["summary"]
        cmap = {c["id"]: c["cid"] for c in all_concepts}
        note("ℹ", "H2", f"이어서: 앞 시간에 한 문제 {len(done)}개를 빼고 남은 것으로 {hour}/{hours}시간을 짰어요")
    elif hours > 1 and groups:
        dk = {(r, d.get("mon")) for r in rooms for d in store.rooms[r].get("demos") or []}
        nb = sum(len(store.rooms[r].get("boss", {}).get("items", [])) for r in rooms) if sel.boxes.get("boss", True) else 0
        plan = split_hours(groups, concepts, hours, sel.frame, dk, T["recall"], T["boss"] * min(nb, 6) - T["gate"])
        keep = set(plan["groups"][hour - 1])
        groups = [g for i, g in enumerate(groups) if i in keep]
        concepts = [c for c in concepts if c["id"] in plan["concepts"][hour - 1]]
        cmap = {c["id"]: c["cid"] for c in all_concepts}
    # 앱 몬스터 번호: 몬스터 · 소레이드 · 여유 모두 m1… (앱에서는 문제 칸 하나 = 몬스터 하나)
    num = 0
    for g in groups:
        num += 1
        g["no"] = num
        g["mid"] = f"m{num}"
        g["form"] = f"🌊 파도 · {g['scope']}" if g.get("wave") else MURI(g["items"][0].get("form", ""))
        if g.get("carry") and not g.get("wave"):
            g["form"] = "🔁 지난 시간 이어서 · " + g["form"]
        g["lv"] = max((LV_SCORE.get(p.get("lv"), 2) for p in g["items"]), default=2)
        for si, p in enumerate(g["items"], 1):
            p_num = f"({si})" if len(g["items"]) > 1 else ""
            g.setdefault("subs", []).append({"p": p, "label": p_num, "si": si})
        if g["kind"] == "monster":
            g["instr"] = _common_instr([print_text(s["p"]) for s in g["subs"]])
        g["label"] = f"몬스터 {num}"          # 앱 칸 자르기 글자(W3) = 「몬스터 n」
        g["kind_name"] = (f"🌊 파도 · {g['scope']} 다시 보기 ({g['room'].split('-')[1]}층 성채 {g['room'].split('-')[2]})"
                          if g.get("wave") else {"monster": "", "soraid": "👾 몬스터 무리", "extra": ""}[g["kind"]])
    where_of = {}    # 문항 id → "몬스터 2 (3)"
    for g in groups:
        for s in g["subs"]:
            where_of[s["p"]["id"]] = (g, s)

    # ── 보스 (B1 ~ B8 · Q1) ──
    boss_items = []
    if sel.boxes.get("boss", True) and hour == hours:   # 여러 시간이면 👑 형성평가는 마지막 시간에만
        want: dict[str, dict] = {}
        for c in chosen:
            f = c["p"].get("F")
            if f:
                want[f"{c['room']}-{f}"] = None
        musts = []
        for rid in rooms:
            items = store.rooms[rid].get("boss", {}).get("items", [])
            ms = [b for b in items if b.get("must")]
            if len(ms) != 1:
                note("⛔", "V6", f"{rid}: ⭐필수 보스 문항이 {len(ms)}개(정확히 1개여야 함)")
            for b in ms:
                musts.append(b["id"])
                want[b["id"]] = None
        all_b = {}
        for rid in rooms:
            for b in store.rooms[rid].get("boss", {}).get("items", []):
                all_b[b["id"]] = (rid, b)
        for fid in want:
            if fid not in all_b:
                note("⛔", "V1", f"문제가 가리키는 보스 문항이 없음: {fid}")
        order = sorted([f for f in want if f in all_b], key=lambda f: (rooms.index(all_b[f][0]), _fno(f)))
        if len(order) > 8:
            keep = [f for f in order if f in musts] + [f for f in order if f not in musts]
            keep = set(keep[:8])
            cut = [f for f in order if f not in keep]
            order = [f for f in order if f in keep]
            note("ℹ", "B6", f"보스 상한 8 → 뺀 문항 {', '.join(cut)}")
        # Q1: 레이드 체력 = ⭐필수 + (OX 아닌 것 먼저) 채워 최대 4 · 나머지 ⭐보너스
        hp = [f for f in order if f in musts]
        pb = [f for f in ((store.rooms[rooms[0]].get("path") or {}).get("boss") or []) if f in order] if len(rooms) == 1 else []
        if pb:   # 게임과 같은 보스 = 원본 기본 길 보스(+ ⭐필수)
            hp += [f for f in pb if f not in hp]
        rest = [] if pb else sorted([f for f in order if f not in musts],
                      key=lambda f: (all_b[f][1].get("type") == "ox", order.index(f)))
        for f in rest:
            if len(hp) >= max(4, len([m for m in musts if m in order])):
                break
            hp.append(f)
        hp_set = set(hp)
        # 학습지 = 앱 순서: 체력 문항(B3 순) → 보너스(B3 순)
        final = [f for f in order if f in hp_set] + [f for f in order if f not in hp_set]
        for f in final:
            rid, b = all_b[f]
            links = []
            for src in b.get("from", []) or []:
                if src in where_of:
                    g, s = where_of[src]
                    links.append((g, s))
            lg = sorted({g["no"] for g, _ in links})
            link_txt = " · ".join(
                f"{g['label']}" + "".join(s["label"] for gg, s in links if gg is g) for g in
                [next(gg for gg, _ in links if gg["no"] == n) for n in lg])
            boss_items.append({"id": f, "room": rid, "b": b, "hp": f in hp_set,
                               "link_mid": f"m{lg[0]}" if lg else "", "link_txt": link_txt,
                               "cid": cmap.get((b.get("k") or [""])[0], "")})
        if not boss_items:
            note("⛔", "V6", "보스 문항이 0개")

    # ── 자동 보충: 전시 확인 · 열쇠 · OX · 개념 체크 ──
    first = rooms[0]
    prev = store.prev_room(first)
    recall = []
    if sel.boxes.get("recall") and hour == 1:
        if prev is None:
            note("ℹ", "V9", f"{first} 는 권의 첫 방 → 전시 확인 생략")
        else:
            rq = store.rooms[first].get("recall")
            if not rq or not rq.get("q"):
                note("⚠", "FT2", f"{first}: 원본에 전시 확인(recall) 없음 → 상자 없음")
            else:
                recall = [{"q": q, "tag": rq.get("tag", "")} for q in _split_recall(rq["q"])]
                note("ℹ", "FT2", "전시 확인 정답이 원본(문항 JSON)에 없음 → 정답 별책에 「원고 참고」로 적음")
    keys = []
    if sel.boxes.get("key") and hour == 1:
        if not sel.keys:
            note("⚠", "FT2", "🔑 입장 열쇠: 아래 목록에서 앞 차시 문제를 2~3개 골라 주세요(고르기 전엔 열쇠 칸이 비어요)")
        for kid in sel.keys:
            if not re.match(r"^[MC]\d-\d+-\d{2}-[PF]\d{2}$", kid):
                note("⛔", "V9", f"열쇠 문항 id 는 방까지 다 쓰기: {kid}")
                continue
            hit = store.item(kid)
            if not hit:
                note("⛔", "V1", f"없는 열쇠 문항: {kid}")
                continue
            kr, kp = hit
            if store.order.index(kr["room"]) >= store.order.index(first):
                note("⛔", "V9", f"열쇠 {kid} 가 이번 방보다 앞 방이 아님")
                continue
            keys.append({"id": kid, "room": kr["room"], "p": kp})
        if len(keys) and not 2 <= len(keys) <= 3:
            note("⚠", "V9", f"입장 열쇠 {len(keys)}개 (2~3 권장)")
    ox_today, ox_past = [], []
    pk = set(cmap)
    if sel.boxes.get("ox_today"):
        pool = [o for rid in rooms for o in store.rooms[rid].get("ox", [])]
        ox_today = _pick_ox(pool, 5, sel.seed, "today|" + ",".join(rooms), pk)
        if len(ox_today) < 5:
            note("⚠", "V10", f"⭕ OX 오늘 {len(ox_today)}문장(5 필요)")
    if sel.boxes.get("ox_past"):
        if prev is None:
            note("⚠", "V10", "⭕ OX 지난: 앞 방이 없음")
        else:
            ox_past = _pick_ox(store.rooms[prev].get("ox", []), 5, sel.seed, "past|" + prev, set())
            if len(ox_past) < 5:
                note("⚠", "V10", f"⭕ OX 지난 {len(ox_past)}문장(5 필요)")
    ox_by_id = {o["id"]: o for rid in rooms for o in store.rooms[rid].get("ox", [])}
    for c in concepts:
        # ✅ 개념 OX 점검(12-14): 개념 설명 뒤 선생님이 함께 풀고 · 중간점검 · 풀이 예시로 쓰는 OX 3개(symox 먼저)
        cks = [ox_by_id[x] for x in c.get("symox", []) if x in ox_by_id]
        cks += [o for rid in rooms for o in store.rooms[rid].get("ox", []) if o.get("k") == c["id"] and o not in cks]
        c["checks"] = cks[:3]
        if len(c["checks"]) < 2:
            note("ℹ", "FT2", f"{c['id']}: ✅ 개념 OX 점검 {len(c['checks'])}개(3 권장)")
        c["check"] = None
        for xid in c.get("symox", []):
            if xid in ox_by_id and ox_by_id[xid] not in ox_today:
                c["check"] = ox_by_id[xid]
                break
        if c["check"] is None and c.get("symox"):
            c["check"] = ox_by_id.get(c["symox"][0])
        if sel.boxes.get("check") and c["check"] is None:
            note("⚠", "FT2", f"{c['id']}: 개념 체크로 쓸 OX 없음")

    # ── 예상 시간 (00-5 6-4 R1 식 · 원고 time.formula 와 같은 꼴) ──
    lv = store.book_of(first)[0]
    minutes, target = (45, 35) if lv == "M" else (50, 40)
    yj_all = set().union(*(yuje_ids(store.rooms[r]) for r in rooms)) if rooms else set()
    t_items = sum(pmin(c["p"], yj_all) for c in chosen)
    mine = {(g["room"], g.get("mon_src")) for g in groups if g["kind"] == "monster" and not g.get("carry")}
    n_demo = len([1 for r in rooms for d in store.rooms[r].get("demos") or [] if (r, d.get("mon")) in mine])
    follow = T["demo"] * n_demo
    t_wave = sum(max(float(w["items"][0].get("min") or 0), T["wave"]) for w in waves)
    # 12-17: 인쇄 학습지의 문제는 모두 그날 다 같이 · 🚪 확인의 문 없음(형성평가가 끝)
    if plan:
        t_items = sum(pmin(p, yj_all) for g in groups if not g.get("wave") for p in g["items"])
    t_boss = T["boss"] * len(boss_items)
    t_gate = T["gate"] if plan and hour < hours else 0
    est = T["entry"] + (T["recall"] if recall else 0) + T["concept"] * len(concepts) + follow + t_items + t_wave + t_boss + t_gate
    formula = (f"입구 {T['entry']} + 지난 확인 {T['recall'] if recall else 0} + 개념 {T['concept']}×{len(concepts)} + 👩‍🏫 예제 {T['demo']}×{n_demo} + "
               f"문항 {t_items:g}" + (f" + 🌊 파도 {t_wave:g}" if waves else "") + f" + 형성평가 {t_boss:g}" + (f" + 🚪 확인 {t_gate}" if t_gate else ""))

    # ── 4 · 배치 ──
    blocks = [{"kind": "head"}]
    if keys:
        blocks.append({"kind": "key", "items": keys})
    if recall:
        blocks.append({"kind": "recall", "lines": recall})
    if ox_past:
        blocks.append({"kind": "ox_past", "items": ox_past, "room": prev})
    # 12-17 선생님 확정(차시팩 = 교과서 순서): 도입 → 개념(+✅ OX) → 👩‍🏫 교사 예제 → 몬스터, 그 뒤는 변주
    # (개념 → 예제 → 몬스터 / 예제 → 몬스터) → 끝 = 고른 몬스터들의 👑 형성평가. 🚪 확인의 문 · 별지 없음.
    # 개념 자리 = 그 개념을 쓰는 첫 몬스터 바로 앞(몬스터 순서는 원고 그대로, 개념은 앞으로만 나감).
    cidx = {c["id"]: i for i, c in enumerate(concepts)}
    shown = 0          # 이미 찍은 개념 수
    demo_done = set()

    def put_concepts(upto):
        nonlocal shown
        while shown <= upto and shown < len(concepts):
            blocks.append({"kind": "concept", "concepts": [concepts[shown]], "step": concepts[shown].get("no", shown + 1), "show_check": True})
            shown += 1

    if not groups:
        put_concepts(len(concepts) - 1)
    for g in groups:
        ks = [cidx[k] for p in g["items"] for k in (p.get("k") or []) if k in cidx]
        if ks or not g.get("carry"):          # 🔁 지난 시간 이어서 = 개념 · 예제는 앞 시간에 이미 함
            put_concepts(max(ks) if ks else (shown - 1 if shown else 0))
        if g["kind"] == "monster" and not g.get("wave") and not g.get("carry"):
            key = (g["room"], g.get("mon_src"))
            if key not in demo_done:
                demo_done.add(key)
                d = next((d for d in store.rooms[g["room"]].get("demos") or [] if d.get("mon") == g.get("mon_src")), None)
                if d:
                    blocks.append({"kind": "demo", "d": d, "g": g})
        blocks.append({"kind": g["kind"], "g": g})
    put_concepts(len(concepts) - 1)
    for i, b in enumerate(boss_items, 1):
        b["no"] = i
    gate = []
    if plan and hour < hours:   # 앞 시간 끝 = 🚪 확인의 문(그 시간 문제 2개 · 새 숫자), 보스는 마지막 시간(12-14 카드 ③)
        gate = gate_items([g for g in groups if not g.get("wave")])
        if gate:
            blocks.append({"kind": "gate", "items": gate})
    if boss_items:
        blocks.append({"kind": "boss", "items": [b for b in boss_items if b["hp"]]})
    more = [b for b in boss_items if not b["hp"]]
    if more:
        blocks.append({"kind": "boss_more", "items": more})
    if sel.boxes.get("memo", True):
        blocks.append({"kind": "memo"})

    r0 = store.rooms[first]
    def short(t):   # 「17방 · 일차함수의 뜻 — …」 → 「17방 일차함수의 뜻」
        a = t.split("—")[0]
        return " ".join(x.strip() for x in a.split("·"))
    title = r0["title"] if len(rooms) == 1 else f"{short(store.rooms[rooms[0]]['title'])} ~ {short(store.rooms[rooms[-1]]['title'])}"
    pid = "-".join([first.lower()] + ([rooms[-1].split("-")[-1]] if len(rooms) > 1 else []))
    if plan:
        title = f"{title} ({hour}/{hours}시간)"
        pid += f"-t{hour}of{hours}"
    return {
        "id": pid, "rooms": rooms, "title": title, "book": r0.get("book", ""), "floor": r0.get("floor", ""),
        "std": [store.rooms[r].get("std", "") for r in rooms],
        "goal": [g for r in rooms for g in (store.rooms[r].get("goal") or [])],
        "school": lv, "minutes": minutes, "target": target, "est": round(est, 1), "formula": formula,
        "concepts": concepts, "groups": groups, "boss": boss_items, "recall": recall, "keys": keys,
        "ox_today": [], "gate": gate, "ox_past": ox_past, "prev": prev, "blocks": blocks, "notes": notes,
        "chosen": [c["p"]["id"] for c in chosen],
        "wave": [w["items"][0]["id"] for w in waves],
        "play": r0.get("play", {}),
        "all_concepts": all_concepts,
        "hours": {"n": hours, "at": hour, "frame": sel.frame, "plan": plan["summary"], "auto": auto} if plan else None,
        "hours1": {"auto": auto, "core": core_only} if not plan else None,
    }
