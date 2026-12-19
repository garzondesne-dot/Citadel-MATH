"""앱 차시팩 JSON (차시 팩 지침 v3 · hero-v2 docs/PACK-GUIDE.md 꼴) — 늘 「풀 팩」(FT1).

판 0 = 학습지에 찍힌 글자(같은 원본 · 같은 순간에 뽑음) · 판 1~6 = 문항 JSON 의 숫자 바꾼 판.
앱 꼴(type)로 바꿀 때 규칙(V4 · 지침 §14):
  * 한 문항의 판 0~6 은 같은 type. 하나라도 정수 아닌 number 답이면 그 문항 전체를 text 로.
  * number 답의 「−」(U+2212)는 앱이 읽는 「-」로.
  * text 답 = 정답 | 인정 답(acc) 을 「|」로 이음.
"""
from __future__ import annotations

from . import mathfmt
import re

SCHEMA = "moduui-dungeon.pack/1.0"
INT_RE = re.compile(r"^-?\d+$")

# 앱 「팩 올리기」 검사(TeacherApp: theme = 빈칸 또는 themes.dungeons 의 열쇠)가 받는 배경 id.
# 앱 v1.1 b254 까지는 rd-d01~d12 가 화면(Ix)에는 있지만 팩 검사 표(themes.dungeons)에는 없음
# → 「던전 배경 rd-dNN 이 도감에 없어요」 ⛔. 앱이 지침(tools/chasipack/docs-app-theme-guide.md)대로 고쳐지면
# APP_RD_THEMES = True 로 바꾸면 rd-dNN 을 그대로 씀.
APP_RD_THEMES = False
APP_THEMES = {"01-burrow", "02-deep-forest", "04-mine", "05-ruins", "06-frost", "07-volcano",
              "11-keyvault", "12-skygarden", "14-chainmine", "15-ridge", "16-twinworks", "17-mirror"}
# rd 던전 → 지금 앱 배경 중 그림이 가장 닮은 것 (눈으로 맞춤)
RD_FALLBACK = {"rd-d01": "02-deep-forest", "rd-d02": "07-volcano", "rd-d03": "06-frost",
               "rd-d04": "05-ruins", "rd-d05": "04-mine", "rd-d06": "02-deep-forest",
               "rd-d07": "16-twinworks", "rd-d08": "11-keyvault", "rd-d09": "17-mirror",
               "rd-d10": "11-keyvault", "rd-d11": "12-skygarden", "rd-d12": "01-burrow"}


def app_theme(bg: str) -> str:
    if APP_RD_THEMES or bg in APP_THEMES:
        return bg
    return RD_FALLBACK.get(bg, "01-burrow")


BLANK_RE = re.compile(r"\(\s*[\u3000 ]*\s*\)|□")


def step_say(q: str, st: dict) -> str:
    """소레이드 단계의 「나의 풀이(say)」 한 줄 — 맞힌 뒤 학생 화면 풀이 기록에 쌓임.
    빈칸 ( ) 이 있으면 그 단계 정답으로 채운 문장, 없으면 「물음 → 답」."""
    parts = st.get("parts")
    ans = [str(x.get("a", "")) for x in parts] if parts else [str(st.get("a", ""))]
    ans = [a.replace("−", "-").strip() for a in ans]
    if st.get("mode") == "choice" and st.get("ch"):
        try:
            ans = [str(st["ch"][int(st.get("a"))])]
        except (ValueError, IndexError, TypeError):
            pass
    holes = BLANK_RE.findall(q)
    if holes and len(holes) == len(ans):
        it = iter(ans)
        return BLANK_RE.sub(lambda m: next(it), q).strip()
    q = q.strip()
    if len(q) > 70:   # 긴 물음은 끝 문장부터 25자 넘을 때까지만 (괄호로 시작하는 꼬리는 앞 문장에 붙임)
        sents = [x for x in re.split(r"(?<=[.?!])\s+(?!\()", q) if x]
        keep = []
        for x in reversed(sents):
            keep.insert(0, x)
            if len(" ".join(keep)) >= 25:
                break
        q = " ".join(keep)
    return f"{q} → {' · '.join(ans)}"


def _norm_minus(s: str) -> str:
    return str(s).replace("−", "-").strip()


def _elems_acc(o: dict, setlike: bool) -> list[str]:
    """원소 목록(elems) 답: 순서 무관(set)이면 모든 순서, 아니면(seq) 그 순서만 · 「, 」「,」 두 꼴.
    옛 앱은 글 답을 「|」로 이은 것 중 하나와 같으면 정답이라 이렇게 펼침(4개 넘으면 쓴 순서만)."""
    el = [str(x).strip() for x in (o.get("elems") or []) if str(x).strip()]
    if not el:
        return []
    import itertools
    orders = list(itertools.permutations(el)) if setlike and len(el) <= 4 else [tuple(el)]
    return [sep.join(_norm_minus(x) for x in od) for od in orders for sep in (", ", ",")] + \
           [sep.join(od) for od in orders for sep in (", ", ",")]


BRACE_MSG = "거의! 중괄호 { } 를 써요"


def _brace_split(answers: list[str], a, q: str) -> tuple[list[str], list[str]]:
    """M-06 · D-중괄호 A (12-19): 답이 집합 꼴 {…} 인데 「원소를 쓰시오」 문제가 아니면
    중괄호 없는 꼴은 정답에서 빼고 near(「거의! 중괄호」로 한 번 되돌림)로 옮기고, 원소 순서를 바꾼 꼴은 {…} 로 감싸 정답에 둠.
    「원소를 모두 쓰시오」 처럼 원소만 묻는 문제는 거꾸로 중괄호 없는 꼴을 보이는 답(맨 앞)으로 둠."""
    a = str(a or "").strip()
    if not (a.startswith("{") and a.endswith("}")) or "|" in a:   # 조건 제시법 {x | …} 은 그대로
        return answers, []
    if "원소" in (q or ""):
        bare = [x for x in answers if not x.startswith("{")]
        return (_uniq(bare) or answers), []
    ok, near = [], []
    for x in answers:
        if x.startswith("{"):
            ok.append(x)
        else:
            near.append(x)
            ok.append("{" + x + "}")
    return _uniq(ok), _uniq(near)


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
        setlike = (p.get("input") or {}).get("mode") == "set" or v.get("mode") == "set"
        ok, near = _brace_split(_uniq([v.get("a", "")] + list(v.get("acc") or []) + list(v.get("acc_alt") or []) + _elems_acc(v, setlike)),
                                v.get("a"), v.get("q", ""))
        out["a"] = "|".join(ok)
        if near:
            out["near"], out["nearMsg"], out["brace"] = near, BRACE_MSG, True
    # 덧칸 · 원본 꼬리 (앱이 모르면 무시)
    out["id"] = p["id"]
    out["v"] = v.get("v")
    if cid:
        out["tag"] = cid
    if p.get("form"):
        out["kind"] = p["form"].replace("소레이드", "몬스터 무리")
    if p.get("lv"):
        out["lv"] = p["lv"]
    if p.get("input"):
        out["input"] = p["input"]
        if p["input"].get("mode") == "photo":
            out["photo"] = True     # 사진 제출 · 자동 채점 없음(rubric 은 grade 에)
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
            if t == "choice" and st.get("ch") and "①" in q:
                q = q[:q.index("①")].rstrip()   # 보기는 ch 로만(앱에서 두 번 보이지 않게)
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
                    ok, near = _brace_split(_uniq([st.get("a", "")] + list(st.get("acc") or []) + _elems_acc(st, st.get("mode") == "set")),
                                            st.get("a"), st.get("q", ""))
                    it["a"] = "|".join(ok)
                    if near:
                        it["near"], it["nearMsg"], it["brace"] = near, BRACE_MSG, True
            # 근거(why) 글은 sol 에 이미 있음 — 옛 앱은 단계 why 를 객체로만 받아 글이면 막으므로 넣지 않음
            if v.get("ctx"):
                it["ctx"] = v["ctx"]
            it["say"] = step_say(st.get("q", ""), st)
            row.append(it)
        out.append(row)
    return out


BOOKS = {"M1": ("중", 1, "수학1"), "M2": ("중", 2, "수학2"), "M3": ("중", 3, "수학3"),
         "C1": ("고", 1, "공통수학1"), "C2": ("고", 1, "공통수학2")}


def _bk(pack: dict) -> str:
    return pack["rooms"][0].split("-")[0]


def _level(pack: dict) -> dict:
    """학교급 · 학년 · 권. 앱(b254)은 아직 이 칸을 읽지 않고 버림(지침 참고) — 앱이 읽게 되면 바로 씀."""
    b = BOOKS.get(_bk(pack))
    if not b:
        return {}
    _, fl, rm = pack["rooms"][0].split("-")
    # order = 교과서 주소 정렬 열쇠: 학교급(1 중 · 2 고)-권-층-방. 글자 순 정렬 = 교과서 순서.
    order = f"{1 if b[0] == '중' else 2}-{_bk(pack)}-{int(fl):02d}-{int(rm):02d}" if rm.isdigit() else ""
    return {"book": _bk(pack), "school": b[0], "grade": b[1], "subject": b[2],
            "order": order, "floorName": pack["floor"], "bookName": pack.get("book", ""),
            "lesson": __import__("chasipack.units", fromlist=["x"]).lesson_name(pack["title"]) if len(pack["rooms"]) == 1 else pack["title"]}


def _unit(pack: dict) -> str:
    # 앱이 지금 보여 주는 칸은 unit 뿐 → 학년 · 과목 · 교과서 단원(게임 층 이름 아님)
    from .units import UNIT
    b = BOOKS.get(_bk(pack))
    fl = "-".join(pack["rooms"][0].split("-")[:2])
    head = f"{b[0]}{b[1]} {b[2]}" if b else _bk(pack)
    return f"{head} · {UNIT.get(fl, pack['floor'])}"


def concept_say(c: dict) -> str:
    """개념 단계의 큰 글씨 줄 = 학습지 STEP 과 같은 공식 정의(첫 문장, 빈칸 채움). 정의가 없으면 lead → easy."""
    from .render import _defs, _fill
    ds = _defs(c)
    if ds:
        return _fill(ds[0]["plain"], ds[0]["ans"])
    return c.get("lead") or c.get("easy", "")


def build(pack: dict, store) -> dict:
    steps = []
    if pack["recall"] or pack["keys"]:
        steps.append({"kind": "intro", "id": "intro", "title": "전시 확인", "img": "review",
                      "say": " / ".join(l["q"] for l in pack["recall"])})
    def concept_step(c):
        # 12-19 D-4 A: say = 공식 정의 한 문장(빈칸 채운 꼴) · 💬 쉬운 말은 easy(앱 보조 줄)
        st = {"kind": "concept", "id": c["cid"], "title": c["title"], "say": concept_say(c), "easy": c.get("easy", "")}
        ck = c.get("check")
        if ck:
            st["check"] = {"type": "ox", "q": ck["t"], "ch": [], "a": "O" if ck["a"] else "X", "why": ck.get("why", "")}
        return st
    # 12-17: 앱 단계 = 학습지와 같은 교과서 순서(개념 → 몬스터 … 변주), 형성평가 보스가 맨 끝
    order = [bk for bk in pack["blocks"] if bk["kind"] in ("concept", "monster", "extra", "soraid")]
    seen_c, seen_g = set(), set()
    for bk in order:
        if bk["kind"] == "concept":
            for c in bk["concepts"]:
                seen_c.add(c["cid"])
                steps.append(concept_step(c))
        else:
            seen_g.add(bk["g"]["mid"])
            steps.append({"kind": "monster", "id": bk["g"]["mid"], "title": bk["g"]["title"]})
    if pack.get("hours"):   # 여러 시간 수업: 형성평가가 묻는 지난 시간 개념은 「다시 보기」 단계로 앞에 둠
        need = [b["cid"] for b in pack["boss"] if b["cid"] and b["cid"] not in seen_c]
        recap = []
        for c in pack.get("all_concepts", []):
            if c["cid"] in need and c["cid"] not in seen_c:
                seen_c.add(c["cid"])
                st = concept_step(c)
                st["title"] = "다시 보기 · " + st["title"]
                recap.append(st)
        at = 1 if steps and steps[0]["kind"] == "intro" else 0
        steps[at:at] = recap
    for c in pack["concepts"]:   # 블록에 없던 것(있으면 안 되지만 빠뜨리지 않게)
        if c["cid"] not in seen_c:
            steps.append(concept_step(c))
    mons = {}
    cmap = {c["id"]: c["cid"] for c in pack["concepts"]}
    for g in pack["groups"]:
        if g["mid"] not in seen_g:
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
    last = pack["rooms"][0].split("-")[-1]
    no = int(last) if last.isdigit() else 0   # 🏰 성채 = 0(차시 번호 없음, 아래 castle 칸)
    out = {
        "schema": SCHEMA,
        "id": pack["id"], "no": no, "title": pack["title"], "unit": _unit(pack),
        **_level(pack),
        "goal": " / ".join(pack["goal"]) if pack["goal"] else "",
        "theme": app_theme(pack["dungeon"]["theme"]),
        "steps": steps, "mons": mons, "boss": boss,
        "img": [], "video": [], "pct": 100,
        "keys": keys, "ox": ox,
        "play": pack.get("play", {}),
        "est": pack["est"], "minutes": pack["minutes"],
        "dungeon": {k: pack["dungeon"][k] for k in ("id", "seed", "how")},
        "src": pack["src"],
        "rooms": pack["rooms"],
    }
    cs = pack.get("castle")
    if cs:   # 🏰 성채 수업(12-15): 방식 · 진도 · 🔒 해금 차시 · 파티 — 앱이 원정/의뢰 게시판/자유 도전으로 띄움
        out["castle"] = {"mode": cs["mode"], "name": cs["name"], "scope": cs["scope"], "progress": cs["progress"],
                         "due": cs["due"], "party": cs["party"], "rule": cs["rule"],
                         "locked": [{"mid": g["mid"], "id": g["items"][0]["id"], "open": g["open"]}
                                    for g in pack["groups"] if g.get("locked")],
                         "reward": "first_clear_only", "replay": "new_version"}
    add_tex(out)
    out["math"] = "tex-katex-v1"
    return out


# 수식 칸: 보이는 글에 분수 · 순환소수가 있으면 같은 이름 + "Tex" 칸을 더함(원래 칸은 그대로 → 옛 앱도 깨지지 않음).
# 앱은 xxxTex 가 있으면 그것을 KaTeX 로 그림($…$ 안만 수식). 정답 칸(a)은 학생 입력과 맞춰야 하므로 손대지 않음.
TEX_KEYS = {"q", "sol", "say", "easy", "ctx", "title", "why", "think", "goal", "text", "label", "hint", "pre", "post"}


def add_tex(o):
    if isinstance(o, dict):
        for k in list(o):
            v = o[k]
            if k in TEX_KEYS and isinstance(v, str) and mathfmt.has_math(v):
                o[k + "Tex"] = mathfmt.tex(v)
            elif k == "ch" and isinstance(v, list) and any(isinstance(x, str) and mathfmt.has_math(x) for x in v):
                o["chTex"] = [mathfmt.tex(x) if isinstance(x, str) else x for x in v]
            else:
                add_tex(v)
    elif isinstance(o, list):
        for x in o:
            add_tex(x)
