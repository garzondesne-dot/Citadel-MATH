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


def wave_candidates(store: Store, first: str) -> list[dict]:
    """🌊 파도 후보 = 같은 권 성채(단원평가) 문항 중 개념이 모두 오늘 방보다 앞 방인 것.
    scope: 「중단원」= 같은 층 성채 · 「대단원」= 앞 층 성채. 🌱 은 파도로 쓰지 않음(어려운 문제를 끼우는 칸)."""
    book = store.book_of(first)
    fl = "-".join(first.split("-")[:2])
    pos = store.order.index(first)
    out = []
    for rid in store.order:
        if store.book_of(rid) != book or not store.is_castle(rid):
            continue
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

    def note(level, code, msg):
        notes.append({"level": level, "code": code, "msg": msg})

    for u in sel.unknown:
        note("⛔", "C0", f"명령에서 못 읽은 말: 「{u}」 — 잘못 읽은 채로 만들지 않음")
    rooms = []
    for rid in sel.rooms:
        if rid not in store.rooms:
            note("⛔", "C0", f"없는 방: {rid}")
        elif store.is_castle(rid):
            note("⛔", "C0", f"{rid} 는 성채(단원평가) — 차시팩 조립 대상이 아님(규칙은 단원평가 설계 때)")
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
            for p in probs:
                sec = p.get("sec")
                if sec in ("m1", "m2", "m3", "m4", "m5"):
                    if sel.monsters and p.get("mon") not in sel.monsters:
                        continue
                    pick.append(p)
                elif sec == "soraid":
                    if sel.soraid is not False:
                        pick.append(p)
                elif sec == "extra":
                    if sel.level == "plus" or sel.boxes.get("challenge"):
                        pick.append(p)
            if sel.level == "basic":
                drop = [p["id"] for p in pick if p.get("lv") == "🔥"]
                pick = [p for p in pick if p.get("lv") != "🔥"]
                if drop:
                    note("ℹ", "C1", f"🌱 중심: 🔥 문항 뺌 {', '.join(d.split('-')[-1] for d in drop)}")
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
    groups = []      # 몬스터 · 소레이드 · 여유
    for c in chosen:
        p = c["p"]
        sec = p.get("sec")
        if sec == "soraid":
            groups.append({"kind": "soraid", "room": c["room"], "items": [p]})
        elif sec == "extra":
            if groups and groups[-1]["kind"] == "extra" and groups[-1]["room"] == c["room"]:
                groups[-1]["items"].append(p)
            else:
                groups.append({"kind": "extra", "room": c["room"], "items": [p]})
        else:
            key = (c["room"], p.get("mon"))
            if groups and groups[-1]["kind"] == "monster" and groups[-1]["key"] == key:
                groups[-1]["items"].append(p)
            else:
                groups.append({"kind": "monster", "room": c["room"], "key": key, "mon_src": p.get("mon"), "items": [p]})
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
            waves.append({"kind": "extra", "wave": True, "scope": c["scope"], "room": c["room"], "items": [p],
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
    # 앱 몬스터 번호: 몬스터 · 소레이드 · 여유 모두 m1… (앱에서는 문제 칸 하나 = 몬스터 하나)
    num = 0
    for g in groups:
        num += 1
        g["no"] = num
        g["mid"] = f"m{num}"
        g["form"] = f"🌊 파도 · {g['scope']}" if g.get("wave") else g["items"][0].get("form", "")
        g["lv"] = max((LV_SCORE.get(p.get("lv"), 2) for p in g["items"]), default=2)
        for si, p in enumerate(g["items"], 1):
            p_num = f"({si})" if len(g["items"]) > 1 else ""
            g.setdefault("subs", []).append({"p": p, "label": p_num, "si": si})
        if g["kind"] == "monster":
            g["instr"] = _common_instr([print_text(s["p"]) for s in g["subs"]])
        g["label"] = f"몬스터 {num}"          # 앱 칸 자르기 글자(W3) = 「몬스터 n」
        g["kind_name"] = (f"🌊 파도 · {g['scope']} 다시 보기 ({g['room'].split('-')[1]}층 성채 {g['room'].split('-')[2]})"
                          if g.get("wave") else {"monster": "", "soraid": "소레이드", "extra": "🔥 도전"}[g["kind"]])
    where_of = {}    # 문항 id → "몬스터 2 (3)"
    for g in groups:
        for s in g["subs"]:
            where_of[s["p"]["id"]] = (g, s)

    # ── 보스 (B1 ~ B8 · Q1) ──
    boss_items = []
    if sel.boxes.get("boss", True):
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
        rest = sorted([f for f in order if f not in musts],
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
    if sel.boxes.get("recall"):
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
    if sel.boxes.get("key"):
        if not sel.keys:
            note("⚠", "FT2", "🔑 열쇠: 원본에 열쇠 칸(K13 key)이 아직 없음 → 「열쇠 M1-1-01-P03,…」로 문항을 직접 고르면 실음")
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
    t_items = sum(float(c["p"].get("min") or 0) for c in chosen)
    follow = 0.0          # 따라 하기 = 원고 time.formula 값(방마다 예제 수가 다름)
    for rid in rooms:
        m = re.search(r"따라 하기 ([\d.]+)", (store.rooms[rid].get("time") or {}).get("formula", ""))
        follow += float(m.group(1)) if m else 2.0
    t_wave = sum(float(w["items"][0].get("min") or 1.5) for w in waves)
    est = 3 + (2 if recall else 0) + 3 * len(concepts) + follow + t_items + t_wave + (5 if boss_items else 0)
    formula = (f"입구 3 + 지난 확인 {2 if recall else 0} + 개념 3×{len(concepts)} + 따라 하기 {follow:g} + "
               f"문항 {t_items:g}" + (f" + 🌊 파도 {t_wave:g}" if waves else "") + f" + 보스 {5 if boss_items else 0}")

    # ── 수업용 보충(원고 md) ──
    scene = None
    if sel.boxes.get("class"):
        from . import mdextra
        mds = {rid: mdextra.read(rid) for rid in rooms}
        for rid, md in mds.items():
            if md is None:
                note("⛔", "C9", f"{rid}: 수업용인데 원고 md 를 못 찾음(CHASIPACK_MD={mdextra.MD_DIR or '없음'})")
        n = 1
        for c in concepts:
            md = mds.get(c["room"]) or {}
            mc = (md.get("concepts") or {}).get(c["id"])
            if not mc or not mc["body"]:
                note("⛔", "C9", f"{c['id']}: 원고 md 에 개념 글 없음")
                continue
            body, ans, n = mdextra.blanks(mc["body"], n)
            c["md"] = {"body": body, "ans": ans, "ex": mdextra.plain(mc["ex"]), "easy": mc["easy"], "trap": mdextra.plain(mc["trap"])}
        for g in groups:
            if g["kind"] == "monster":
                md = mds.get(g["room"]) or {}
                mt = (md.get("mon_title") or {}).get(g["items"][0].get("mon") or g["no"])
                if mt and mt != g.get("form"):      # 문항 JSON form 이 괄호에서 잘린 것(예: 「y = k/(x − p」) 바로잡기
                    note("ℹ", "C9", f"{g['label']} 이름 「{g.get('form')}」 → 원고 「{mt}」")
                    g["form"] = mt
                f = (md.get("follow") or {}).get(g["items"][0].get("mon") or g["no"])
                if f:
                    g["follow"] = f
        md0 = mds.get(first) or {}
        if recall and md0.get("recall"):
            ra = md0.get("recall_a") or []
            recall = [{"q": q, "tag": recall[0]["tag"], "a": (ra[i] if i < len(ra) else "")} for i, q in enumerate(md0["recall"][:3])]
            notes[:] = [x for x in notes if "전시 확인 정답이 원본" not in x["msg"]]
        if md0.get("scene"):
            scene = {"t": md0["scene"], "said": md0.get("said", [])[:2]}
        # 풀이 칸: 「답만 쓰면 되나?」(판형 규칙 §2) — 아니면 [계산]. 원본 꼬리표는 그대로 두고 학습지에서만 씀.
        CALC = re.compile(r"하시오")       # 기초 학생 기준(검수 #1 ④): 지시문이 있는 [단답] 은 모두 풀이 칸
        for c in chosen:
            p = c["p"]
            if p.get("tag") == "단답" and CALC.search(p.get("ws") or p["vers"][0].get("q", "")):
                p["ws_tag"] = "계산"
        for b in boss_items:
            bb = b["b"]
            if bb.get("tag") == "단답" and CALC.search(bb.get("ws") or bb["vers"][0].get("q", "")):
                bb["ws_tag"] = "계산"

    # ── 4 · 배치 ──
    blocks = [{"kind": "head"}]
    if scene:
        blocks.append({"kind": "scene", "scene": scene})
    if keys:
        blocks.append({"kind": "key", "items": keys})
    if recall:
        blocks.append({"kind": "recall", "lines": recall})
    if ox_past:
        blocks.append({"kind": "ox_past", "items": ox_past, "room": prev})
    if concepts and sel.boxes.get("class") and any(c.get("md") for c in concepts):
        # 수업용 개념 글은 길어서 한 블록이면 쪽을 통째로 넘김 → 2개씩(한 단에 하나) 나눔
        for i in range(0, len(concepts), 2):
            blocks.append({"kind": "concept", "concepts": concepts[i:i + 2], "show_check": bool(sel.boxes.get("check")), "cont": i > 0})
    elif concepts:
        blocks.append({"kind": "concept", "concepts": concepts, "show_check": bool(sel.boxes.get("check"))})
    mons = [g for g in groups if g["kind"] == "monster"]
    shelter_after = None
    if ox_today and mons:
        mountain = max(mons, key=lambda g: (g["lv"], g["no"]))
        shelter_after = mountain["no"] if mountain is not mons[-1] else (mons[-2]["no"] if len(mons) > 1 else mons[-1]["no"])
    for g in groups:
        blocks.append({"kind": g["kind"], "g": g})
        if shelter_after is not None and g["no"] == shelter_after:
            blocks.append({"kind": "shelter", "items": ox_today})
    if boss_items:
        blocks.append({"kind": "boss", "items": boss_items})
    if sel.boxes.get("memo", True) and not sel.boxes.get("class"):   # 수업용은 문항마다 풀이 칸이 있어 메모 상자 뺌
        blocks.append({"kind": "memo"})

    r0 = store.rooms[first]
    def short(t):   # 「17방 · 일차함수의 뜻 — …」 → 「17방 일차함수의 뜻」
        a = t.split("—")[0]
        return " ".join(x.strip() for x in a.split("·"))
    title = r0["title"] if len(rooms) == 1 else f"{short(store.rooms[rooms[0]]['title'])} ~ {short(store.rooms[rooms[-1]]['title'])}"
    pid = "-".join([first.lower()] + ([rooms[-1].split("-")[-1]] if len(rooms) > 1 else []))
    return {
        "id": pid, "rooms": rooms, "title": title, "book": r0.get("book", ""), "floor": r0.get("floor", ""),
        "std": [store.rooms[r].get("std", "") for r in rooms],
        "goal": [g for r in rooms for g in (store.rooms[r].get("goal") or [])],
        "school": lv, "minutes": minutes, "target": target, "est": round(est, 1), "formula": formula,
        "concepts": concepts, "groups": groups, "boss": boss_items, "recall": recall, "keys": keys,
        "ox_today": ox_today, "ox_past": ox_past, "prev": prev, "blocks": blocks, "notes": notes,
        "chosen": [c["p"]["id"] for c in chosen],
        "wave": [w["items"][0]["id"] for w in waves],
        "play": r0.get("play", {}),
    }
