"""앱 차시팩 JSON (차시 팩 지침 v3 · hero-v2 docs/PACK-GUIDE.md 꼴) — 늘 「풀 팩」(FT1).

판 0 = 학습지에 찍힌 글자(같은 원본 · 같은 순간에 뽑음) · 판 1~6 = 문항 JSON 의 숫자 바꾼 판.
앱 꼴(type)로 바꿀 때 규칙(V4 · 지침 §14):
  * 한 문항의 판 0~6 은 같은 type. 하나라도 정수 아닌 number 답이면 그 문항 전체를 text 로.
  * number 답의 「−」(U+2212)는 앱이 읽는 「-」로.
  * text 답 = 정답 | 인정 답(acc) 을 「|」로 이음.
"""
from __future__ import annotations

import re

SCHEMA = "moduui-dungeon.pack/1.0"
INT_RE = re.compile(r"^-?\d+$")


def _norm_minus(s: str) -> str:
    return str(s).replace("−", "-").strip()


def _uniq(xs):
    out = []
    for x in xs:
        x = str(x).strip()
        if x and x not in out:
            out.append(x)
    return out


def _grade_keys(v: dict) -> dict:
    skip = {"v", "q", "a", "sol", "ch", "think_hint", "wrong", "steps", "ctx", "fig", "talk", "ox_id", "pick", "sol_from"}
    return {k: v[k] for k in v if k not in skip}


def _base_type(p: dict) -> str:
    t = p.get("type")
    if t == "number":
        ok = all(INT_RE.match(_norm_minus(v.get("a", ""))) for v in p["vers"] if "a" in v)
        return "number" if ok else "text"
    if t == "choice":
        return "choice"
    if t == "ox":
        return "ox"
    if t == "blanks":
        ok = all(v.get("parts") and not any("," in str(x.get("a", "")) for x in v["parts"]) for v in p["vers"])
        return "blanks" if ok else "text"
    return "text"   # text · matrix


def item(p: dict, v: dict, cid: str, atype: str) -> dict:
    out = {"type": atype, "q": v.get("q", ""), "ch": [], "sol": v.get("sol", "")}
    if atype == "choice":
        out["ch"] = list(v.get("ch") or [])
        out["a"] = str(v.get("a"))
    elif atype == "ox":
        out["a"] = "O" if str(v.get("a")).upper() in ("O", "TRUE", "○") else "X"
    elif atype == "number":
        out["a"] = _norm_minus(v.get("a"))
    elif atype == "blanks":
        out["a"] = ",".join(_norm_minus(x.get("a", "")) for x in v["parts"])
    else:
        out["a"] = "|".join(_uniq([v.get("a", "")] + list(v.get("acc") or []) + list(v.get("acc_alt") or [])))
    # 덧칸 · 원본 꼬리 (앱이 모르면 무시)
    out["id"] = p["id"]
    out["v"] = v.get("v")
    if cid:
        out["tag"] = cid
    if p.get("form"):
        out["kind"] = p["form"]
    if p.get("lv"):
        out["lv"] = p["lv"]
    if p.get("input"):
        out["input"] = p["input"]
    if v.get("think_hint"):
        out["think"] = v["think_hint"]
    if v.get("wrong"):
        out["mis"] = v["wrong"]
    if v.get("fig"):
        out["fig"] = v["fig"]
        out["figNeed"] = True
    g = _grade_keys(v)
    if g:
        out["grade"] = g
    return out


def _step_type(st: dict) -> str:
    m = st.get("mode")
    if m == "choice":
        return "choice"
    if m == "num" and INT_RE.match(_norm_minus(st.get("a", ""))):
        return "number"
    return "text"


def chain_vers(p: dict) -> list[list[dict]]:
    # 단계 자리마다 모든 판에서 같은 type (지침 §14): 한 판이라도 text 면 그 자리는 text
    kinds = {}
    for v in p["vers"]:
        for si, st in enumerate(v.get("steps", [])):
            kinds.setdefault(si, set()).add(_step_type(st))
    unify = {si: (ks.pop() if len(ks) == 1 else "text") for si, ks in kinds.items()}
    out = []
    for v in p["vers"]:
        row = []
        for si, st in enumerate(v.get("steps", [])):
            t = unify[si]
            q = st.get("q", "")
            if si == 0 and v.get("ctx"):
                q = f"{v['ctx']} {q}"
            it = {"type": t, "q": q, "ch": list(st.get("ch") or []) if t == "choice" else [],
                  "sol": st.get("sol") or v.get("sol") or "", "label": st.get("label", ""), "id": p["id"], "v": v.get("v")}
            if t == "choice":
                it["a"] = str(st.get("a"))
            elif t == "number":
                it["a"] = _norm_minus(st.get("a"))
            else:
                parts = st.get("parts")
                if parts:
                    it["a"] = " · ".join(_norm_minus(x.get("a", "")) for x in parts)
                    it["parts"] = parts
                else:
                    it["a"] = "|".join(_uniq([st.get("a", "")] + list(st.get("acc") or [])))
            if v.get("ctx"):
                it["ctx"] = v["ctx"]
            row.append(it)
        out.append(row)
    return out


def build(pack: dict, store) -> dict:
    steps = []
    if pack["recall"] or pack["keys"]:
        steps.append({"kind": "intro", "id": "intro", "title": "전시 확인", "img": "review",
                      "say": " / ".join(l["q"] for l in pack["recall"])})
    for c in pack["concepts"]:
        st = {"kind": "concept", "id": c["cid"], "title": c["title"], "say": c.get("easy", "")}
        ck = c.get("check")
        if ck:
            st["check"] = {"type": "ox", "q": ck["t"], "ch": [], "a": "O" if ck["a"] else "X", "why": ck.get("why", "")}
        steps.append(st)
    mons = {}
    cmap = {c["id"]: c["cid"] for c in pack["concepts"]}
    for g in pack["groups"]:
        steps.append({"kind": "monster", "id": g["mid"], "title": g["title"]})
        if g["kind"] == "soraid":
            vers = chain_vers(g["subs"][0]["p"])
            m = {"title": g["title"], "sprite": g["sprite"], "attack": g["attack"], "chain": True, "vers": vers}
        else:
            nv = max(len(s["p"]["vers"]) for s in g["subs"])
            vers = []
            for vi in range(nv):
                row = []
                for s in g["subs"]:
                    p = s["p"]
                    vs = p["vers"]
                    v = vs[vi] if vi < len(vs) else vs[1 + (vi - 1) % (len(vs) - 1)] if len(vs) > 1 else vs[0]
                    row.append(item(p, v, cmap.get((p.get("k") or [""])[0], ""), _base_type(p)))
                vers.append(row)
            m = {"title": g["title"], "sprite": g["sprite"], "attack": g["attack"], "vers": vers}
        mons[g["mid"]] = m
    boss = None
    if pack["boss"]:
        bl = pack["boss"]
        nv = max(len(b["b"]["vers"]) for b in bl)
        vers = []
        for vi in range(nv):
            row = []
            for b in bl:
                vs = b["b"]["vers"]
                v = vs[vi] if vi < len(vs) else vs[1 + (vi - 1) % (len(vs) - 1)] if len(vs) > 1 else vs[0]
                row.append(item(b["b"], v, b["cid"], _base_type(b["b"])))
            vers.append(row)
        dn = pack["dungeon"]
        boss = {"title": f"형성평가 · {dn['boss_name']}", "sprite": dn["boss_sprite"],
                "items": len(bl), "hpItems": sum(1 for b in bl if b["hp"]),
                "tags": [b["cid"] or (pack["concepts"][0]["cid"] if pack["concepts"] else "") for b in bl],
                "links": [b["link_mid"] for b in bl],
                "ids": [b["id"] for b in bl], "must": [bool(b["b"].get("must")) for b in bl],
                "vers": vers}
        steps.append({"kind": "boss", "id": "sum", "title": "형성평가"})
    keys = []
    for k in pack["keys"]:
        p = k["p"]
        at = _base_type(p)
        keys.append({"id": k["id"], "vers": [item(p, v, "", at) for v in p["vers"][:3]]})
    ox = [o for rid in pack["rooms"] for o in store.rooms[rid].get("ox", [])]
    no = int(pack["rooms"][0].split("-")[-1])
    out = {
        "schema": SCHEMA,
        "id": pack["id"], "no": no, "title": pack["title"], "unit": pack["floor"],
        "goal": " / ".join(pack["goal"]) if pack["goal"] else "",
        "theme": pack["dungeon"]["theme"],
        "steps": steps, "mons": mons, "boss": boss,
        "img": [], "video": [], "pct": 100,
        "keys": keys, "ox": ox,
        "play": pack.get("play", {}),
        "est": pack["est"], "minutes": pack["minutes"],
        "dungeon": {k: pack["dungeon"][k] for k in ("id", "seed", "how")},
        "src": pack["src"],
        "rooms": pack["rooms"],
    }
    return out
