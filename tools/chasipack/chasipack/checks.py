"""조립 전 검사 V (00-6 §5-1 · 5-3). 검사는 막기만 하고 고치지 않는다.

등급: ⛔ 막음(만들지 않음) · ⚠ 경고(선생님이 「계속」해야 만듦) · ℹ 알림(만듦).
"""
from __future__ import annotations

import re

ANSWER_ONLY = {"빈칸", "OX", "고르기", "선택", "단답"}
WRITE = {"계산", "서술"}
TAGS = ANSWER_ONLY | WRITE

BAN_ALONE = [r"위의\s*(?:그림|식|문제|표|그래프|글|조건|결과)", r"앞에서\s*(?:구한|본|푼|나온|만든|배운|쓴)", r"개념\s*\d\s*의", r"따라\s*하기\s*\d?\s*의", r"(?<![A-Za-z가-힣)′\]⁰¹²³⁴⁵⁶⁷⁸⁹⁻])\(\d\)\s*의", r"위\s*식", r"앞\s*문제", r"졸개\s*\d\s*의"]
FIG_WORDS = [r"(?<![가-힣])그림에서", r"그림과 같이", r"그림을 보고", r"다음 그림", r"오른쪽 그림"]
JOSA_HOLDER = re.compile(r"(은\(는\)|는\(은\)|을\(를\)|를\(을\)|이\(가\)|가\(이\)|와\(과\)|과\(와\)|\(으\)로)")
ONE_X = re.compile(r"(?<![\w.,/])1(?=[a-z](?![a-z]))")
PLUS_ZERO = re.compile(r"(?<![₀-₉A-Za-z])[+−]\s*0(?![\d.,/!₀-₉])")
ASCII_MINUS = re.compile(r"(?:(?<=\s)|(?<=^))-(?=\s*\d)|(?<=\d)\s+-\s+(?=\d)")
INT_RE = re.compile(r"^[−-]?\d+$")


def _f(level, code, msg, where=""):
    return {"level": level, "code": code, "msg": msg, "where": where}


def _texts(v: dict) -> list[str]:
    out = [v.get("q") or "", v.get("ctx") or ""]
    for st in v.get("steps", []) or []:
        out.append(st.get("q") or "")
    return [t for t in out if t]


def _qkey(v: dict) -> str:
    """판 비교용: 문제 글 + 보기 + 그림 (정답 빼고)."""
    import json as _j
    return "␞".join(_texts(v)) + "␞" + "␟".join(map(str, v.get("ch") or [])) + "␞" + \
        (_j.dumps(v.get("fig"), ensure_ascii=False, sort_keys=True) if v.get("fig") else "")


def _key(v: dict) -> str:
    return _qkey(v) + "⟶" + _ans(v)


def _ans(v: dict) -> str:
    if "a" in v:
        return str(v["a"])
    return " | ".join(str(st.get("a")) for st in v.get("steps", []) or [])


def check_item(p: dict, where: str, is_boss=False) -> list[dict]:
    out = []
    pid = p["id"]
    vers = p.get("vers") or []
    # V2 빈 칸
    if not vers:
        return [_f("⛔", "V2", f"{pid}: 판이 하나도 없음", where)]
    v0 = vers[0]
    if not _texts(v0):
        out.append(_f("⛔", "V2", f"{pid}: 판 0 문제 글 없음", where))
    if "a" not in v0 and not v0.get("steps"):
        out.append(_f("⛔", "V2", f"{pid}: 판 0 정답 없음", where))
    for k in ("tag", "type", "form"):
        if not p.get(k):
            out.append(_f("⛔", "V2", f"{pid}: {k} 칸 없음", where))
    if not is_boss and not p.get("lv"):
        out.append(_f("⛔", "V2", f"{pid}: 수준(lv) 없음", where))
    if not is_boss and p.get("sec") not in ("extra", "wave") and not p.get("F"):
        out.append(_f("⛔", "V2", f"{pid}: 형성평가 짝 F 없음", where))
    for v in vers:
        if not v.get("steps") and not (v.get("sol") or "").strip():
            out.append(_f("⛔", "V2", f"{pid} 판 {v.get('v')}: sol(까닭 한 줄) 없음", where))
            break
    # V14 꼬리표
    if p.get("tag") not in TAGS:
        out.append(_f("⛔", "V14", f"{pid}: 판형 꼬리표 「{p.get('tag')}」 를 모름 → 단을 정할 수 없음", where))
    # V3 정답 검산(문항 JSON 단계의 독립 검산 결과)
    chk = p.get("check") or ""
    if not chk.startswith("✅"):
        if chk.startswith("👀"):
            out.append(_f("ℹ", "V3", f"{pid}: {chk}", where))
        else:
            out.append(_f("⛔", "V3", f"{pid}: 원본 검산 표시 「{chk or '없음'}」", where))
    # V4 판마다 꼴 · 보기 범위
    t = p.get("type")
    for v in vers:
        if v.get("steps"):
            for st in v["steps"]:
                if st.get("mode") == "choice":
                    ch = st.get("ch") or []
                    if not str(st.get("a", "")).isdigit() or not 0 <= int(st["a"]) < len(ch):
                        out.append(_f("⛔", "V4", f"{pid} 판 {v.get('v')} {st.get('label')}: 보기 번호가 범위 밖", where))
            continue
        if t == "choice":
            ch = v.get("ch") or []
            a = str(v.get("a", ""))
            if len(ch) < 2:
                out.append(_f("⛔", "V4", f"{pid} 판 {v.get('v')}: 보기 {len(ch)}개", where))
            elif not a.isdigit() or not 0 <= int(a) < len(ch):
                out.append(_f("⛔", "V4", f"{pid} 판 {v.get('v')}: 정답 번호 {a} 가 보기 범위 밖", where))
            # V17 값이 같은 보기 · 오답마다 오개념
            norm = [re.sub(r"\s+", "", str(c)) for c in ch]
            if len(set(norm)) != len(norm):
                out.append(_f("⛔", "V17", f"{pid} 판 {v.get('v')}: 같은 보기가 둘", where))
        elif t == "ox":
            if str(v.get("a")).upper() not in ("O", "X", "TRUE", "FALSE"):
                out.append(_f("⛔", "V4", f"{pid} 판 {v.get('v')}: OX 답이 「{v.get('a')}」", where))
    if t == "choice":
        wr = v0.get("wrong") or {}
        miss = [str(i) for i in range(len(v0.get("ch") or [])) if str(i) != str(v0.get("a")) and str(i) not in wr]
        if miss:
            out.append(_f("ℹ", "V17", f"{pid}: 오답 보기 {','.join(miss)} 에 오개념 꼬리표 없음(P29)", where))
    # V18 판끼리 다름
    seen = {}
    for v in vers:
        key = _key(v)
        if key in seen:
            out.append(_f("⛔", "V18", f"{pid}: 판 {seen[key]} 과 판 {v.get('v')} 가 같은 문제", where))
        seen.setdefault(key, v.get("v"))
    if len(vers) > 1 and not v0.get("steps"):
        s0 = (v0.get("sol") or "").strip()
        for v in vers[1:]:
            n_s0 = set(re.findall(r"\d+", s0))
            n_q0 = set(re.findall(r"\d+", " ".join(_texts(v0))))
            n_qv = set(re.findall(r"\d+", " ".join(_texts(v))))
            if s0 and (v.get("sol") or "").strip() == s0 and _ans(v) != _ans(v0) and (n_s0 & n_q0) - n_qv:
                out.append(_f("⛔", "V18", f"{pid} 판 {v.get('v')}: sol 이 판 0 글 그대로(정답은 다름)", where))
                break
    # V22 판 수
    if len(vers) < 3:
        out.append(_f("ℹ", "V22", f"{pid}: 숫자 바꾼 판 {len(vers) - 1}개(2개 이상 필요 · 게시판에 안 나옴)", where))
    # V19 생성기 범위
    a0 = str(v0.get("a", ""))
    lim = max(9999, 10 * abs(int(a0.replace("−", "-")))) if INT_RE.match(a0) else 9999
    for v in vers[1:]:
        a = str(v.get("a", ""))
        if INT_RE.match(a) and abs(int(a.replace("−", "-"))) > lim:
            out.append(_f("⚠", "V19", f"{pid} 판 {v.get('v')}: 정답 {a} 가 생성 범위(판 0 의 10배 · 최소 9999 = {lim}) 넘음", where))
    # V11 · V12 · V20 · V21 글
    for v in vers:
        has_fig = bool(v.get("fig"))
        for tx in _texts(v):
            for pat in BAN_ALONE:
                m = re.search(pat, tx)
                if m:
                    soft = has_fig and re.search(r"그림|표", tx[m.start():m.end() + 6])
                    out.append(_f("⚠" if soft else "⛔", "V11",
                                  f"{pid} 판 {v.get('v')}: 혼자 안 풀림 「{m.group(0)}」" + (" (그림은 함께 나감 · 말만 고치면 됨)" if soft else ""), where))
            mm = re.search(r"몬스터\s*\d", tx)
            if mm:
                out.append(_f("⛔", "V11", f"{pid} 판 {v.get('v')}: 다른 칸을 가리킴 「{mm.group(0)}」 (혼자 안 풀림 · 칸 자르기 글자와 겹침 W3)", where))
            if not has_fig and t != "ox":
                for pat in FIG_WORDS:
                    if re.search(pat, tx):
                        out.append(_f("⛔", "V21", f"{pid} 판 {v.get('v')}: 「{re.search(pat, tx).group(0)}」 인데 그 판에 그림 없음", where))
            if re.search(r"\(단[^)]*또는", tx):
                out.append(_f("⛔", "V12", f"{pid} 판 {v.get('v')}: 단서에 「또는」", where))
            if JOSA_HOLDER.search(tx):
                out.append(_f("⛔", "V20", f"{pid} 판 {v.get('v')}: 조사 자리표시 「{JOSA_HOLDER.search(tx).group(0)}」", where))
            if ONE_X.search(tx) and t != "ox":
                out.append(_f("⛔", "V20", f"{pid} 판 {v.get('v')}: 「1x」 꼴", where))
            if PLUS_ZERO.search(tx) and t != "ox":
                out.append(_f("⚠", "V20", f"{pid} 판 {v.get('v')}: 「± 0」 꼴 「{PLUS_ZERO.search(tx).group(0)}」", where))
            if ASCII_MINUS.search(tx):
                out.append(_f("⚠", "V20", f"{pid} 판 {v.get('v')}: 영문 하이픈을 빼기로 씀", where))
    if vers and vers[0].get("fig"):
        nofig = [str(v.get("v")) for v in vers[1:] if not v.get("fig")]
        if nofig:
            out.append(_f("⛔", "V21", f"{pid}: 판 0 은 그림이 있는데 판 {','.join(nofig)} 에 그림 없음", where))
    # 원본 단계 검사 결과
    return out


def run(store, pack: dict, history: dict) -> list[dict]:
    out = [dict(n, where=n.get("where", "조립")) for n in store.problems]
    out += [dict(n, where="조립") for n in pack["notes"]]
    if not pack.get("rooms"):
        return out
    rooms = pack["rooms"]
    # 원본 문항 JSON 단계 검사 결과 넘겨받기
    for rid in rooms:
        for c in store.rooms[rid].get("checks", []) or []:
            if c.get("level") == "⛔":
                out.append(_f("⛔", c.get("code", "V?"), f"원본 단계: {c.get('msg')}", rid))
        n_w = sum(1 for c in store.rooms[rid].get("checks", []) or [] if c.get("level") == "⚠")
        if n_w:
            out.append(_f("ℹ", "V0", f"{rid}: 문항 JSON 단계 ⚠ {n_w}개(힌트 빌림 등) — 보고서는 문항JSON 폴더", rid))
        src = store.rooms[rid].get("src") or {}
        if not (src.get("md") and (src.get("drive_id") or src.get("folder"))):
            out.append(_f("⛔", "V13", f"{rid}: 창작 기록(src) 빔", rid))
    out.append(_f("ℹ", "V13", "8어절 겹침 검사는 원고 단계 결과를 씀(이 프로그램에는 비교할 교과서 글이 없음)"))
    # 문항
    concept_ids = {k["id"] for rid in rooms for k in store.rooms[rid].get("concepts", [])}
    for g in pack["groups"]:
        for s in g["subs"]:
            p = s["p"]
            w = f"{g['label']}{s['label']}"
            got = check_item(p, w)
            from . import render as _r   # 학습지 글 꼴 (V24)
            bad = _r.print_issues(print_text(p), bool((p.get("vers") or [{}])[0].get("fig") or p.get("fig")))
            if bad:
                got.append(_f("⚠", "V24", f"{w}: 학습지 글에 원고 서식이 남음({' · '.join(bad)}) — 문항 JSON ws 를 고칠 것", p["id"]))
            if pack.get("castle"):   # 🏰 성채 문항은 단원평가 그 자체 → 형성평가 짝(F) 없음이 정상
                got = [f for f in got if "형성평가 짝 F" not in f["msg"]]
            out += got
            for k in p.get("k", []):
                if concept_ids and k not in concept_ids and not any(k.startswith(r) for r in rooms):
                    pass
                elif concept_ids and k not in concept_ids:
                    out.append(_f("⛔", "V1", f"{p['id']}: 개념 {k} 가 원본에 없음", w))
    bl = pack["boss"]
    for b in bl:
        out += check_item(b["b"], "형성평가", is_boss=True)
        for src in b["b"].get("from", []) or []:
            if not store.item(src):
                out.append(_f("⛔", "V1", f"{b['id']}: from {src} 가 없음", "형성평가"))
    # V5 겹친 문제 · V15 형성평가 ≠ 몬스터
    seen = {}
    def norm(t): return re.sub(r"\s+", "", t or "")
    for g in pack["groups"]:
        for s in g["subs"]:
            q = norm(_qkey(s["p"]["vers"][0]))
            if q in seen:
                out.append(_f("⛔", "V5", f"{s['p']['id']} 와 {seen[q]} 판 0 이 같은 문제", g["label"]))
            seen[q] = s["p"]["id"]
    v0_ans = {s["p"]["id"]: _ans(s["p"]["vers"][0]) for g in pack["groups"] for s in g["subs"]}
    for b in bl:
        q = norm(_qkey(b["b"]["vers"][0]))
        if q in seen:
            out.append(_f("⛔", "V15", f"{b['id']} 판 0 이 {seen[q]} 판 0 과 같은 문제", "형성평가"))
        seen[q] = b["id"]
        for src in b["b"].get("from", []) or []:
            if src in v0_ans and v0_ans[src].strip() and v0_ans[src].strip() == _ans(b["b"]["vers"][0]).strip() \
                    and b["b"].get("type") not in ("ox", "choice"):
                out.append(_f("⚠", "V15", f"{b['id']} 정답이 이어진 {src} 판 0 정답과 같음(N4)", "형성평가"))
    # V6 보스
    if bl:
        n = len(bl)
        hp = sum(1 for b in bl if b["hp"])
        if not 1 <= n <= 8:
            out.append(_f("⛔", "V6", f"보스 문항 {n}개(1~8)"))
        if not 1 <= hp <= n:
            out.append(_f("⛔", "V6", f"체력 문항 {hp}개 (1 ≤ 체력 ≤ {n})"))
        for rid in rooms:
            if not any(b["room"] == rid and b["b"].get("must") for b in bl):
                out.append(_f("⛔", "V6", f"{rid} 의 ⭐필수 보스 문항이 빠짐"))
        kinds = [bk["kind"] for bk in pack["blocks"]]
        after = pack["blocks"][kinds.index("boss"):] if "boss" in kinds else []
        if any(bk["kind"] in ("monster", "soraid", "extra") and bk["g"].get("layer", "base") == "base" for bk in after):
            out.append(_f("⛔", "V6", "보스 뒤에 문제 블록이 있음(B4)"))
        if len(rooms) == 1 and not 3 <= hp <= 4:
            out.append(_f("⚠", "V8", f"레이드 체력 문항 {hp}개 (방 하나 = 3~4)"))
    # V7 산
    def is_mountain(g):   # 산 = 소레이드 또는 모든 소문항이 🔥 인 몬스터
        return g["kind"] == "soraid" or all(s["p"].get("lv") == "🔥" for s in g["subs"])
    for rid in ([] if pack.get("castle") else rooms):
        m = [g for g in pack["groups"] if g["room"] == rid and is_mountain(g) and g.get("layer", "base") == "base"]
        if len(m) > 1:
            out.append(_f("ℹ", "V7", f"{rid}: 산(몬스터 무리 · 🔥)이 {len(m)}개 — 학생이 굳을 수 있음(S8)"))
    gs = [g for g in pack["groups"] if g.get("layer", "base") == "base"]   # ⚔ · 🔥 층은 원래 어려운 것끼리 모임
    cas = pack.get("castle")
    if cas:   # 🏰 성채: 문항 차례 · 수는 성채 설계 그대로(산 · 마리 수 기준 안 씀)
        gs = []
    for a, b in zip(gs, gs[1:]):
        if is_mountain(a) and is_mountain(b):
            out.append(_f("ℹ", "V7", f"{a['label']} · {b['label']} 어려운 것이 이어짐(교과서 순서 그대로)"))
    # V8 양 · 시간
    if len(rooms) == 1 and not cas:
        nm = sum(1 for g in gs if g["kind"] == "monster")
        if nm != 3:
            out.append(_f("ℹ", "V8", f"몬스터 {nm}마리 (기준 3)"))
    if cas and cas["mode"] != "expedition":
        pass   # 의뢰 · 자유 도전 = 수업 밖에서 푸는 것
    elif pack["est"] > pack["minutes"]:
        out.append(_f("⚠", "V8", f"예상 {pack['est']}분 > 차시 {pack['minutes']}분" + (" — 문제를 빼거나 「📜 의뢰 게시판」(과제)으로" if cas else "")))
    elif pack["est"] > pack["target"] + 0.5:
        out.append(_f("ℹ", "V8", f"예상 {pack['est']}분 > 권장 {pack['target']}분(여유 {pack['minutes'] - pack['est']:.1f}분)"))
    # V9 전시 · 열쇠
    if pack["recall"] and not 1 <= len(pack["recall"]) <= 3:
        out.append(_f("⛔", "V9", f"전시 확인 {len(pack['recall'])}줄(1~3)"))
    # V23 열쇠 금지어
    words = set()
    for c in pack["concepts"]:
        t = c.get("title", "").split("—")[0].strip()
        if len(t) >= 2:
            words.add(t)
    for k in pack["keys"]:
        out += check_item(k["p"], "🔑 열쇠")
        for v in k["p"]["vers"][:3]:
            for w in words:
                if w and any(w in tx for tx in _texts(v)):
                    out.append(_f("⛔", "V23", f"열쇠 {k['id']} 에 이번 방에서 처음 배우는 말 「{w}」", "🔑 열쇠"))
    # V10 OX
    for name, xs in (("오늘", pack["ox_today"]), ("지난", pack["ox_past"])):
        if xs:
            t = sum(1 for o in xs if o["a"] is True)
            if abs(t - (len(xs) - t)) > 1:
                out.append(_f("⚠", "V10", f"⭕ OX {name}: ⭕{t} : ✕{len(xs) - t} 균형 아님"))
            for o in xs:
                if not o.get("why"):
                    out.append(_f("⚠", "V10", f"{o['id']}: why 없음"))
    # V16 앞 방과 같은 배치
    prev = pack.get("prev")
    if prev and prev in history and history[prev].get("dungeon") == pack["dungeon"]["id"]:
        out.append(_f("⚠", "V16", f"앞 방 {prev} 팩과 같은 던전 {pack['dungeon']['id']}"))
    return out


WRITE_RE = re.compile(r"쓰시오|써넣|나타내시오|쓰고|적으시오")


def needs_choices(t: str, ch) -> bool:
    """보기형(ch 있음)인데 종이에서도 고르는 문제인가 — 「쓰시오 · 나타내시오」 처럼 직접 쓰는 문제는 보기 없이 둠."""
    return bool(ch) and not WRITE_RE.search(t or "")


def choices_text(ch: list) -> str:
    return " ".join(f"{'①②③④⑤⑥⑦⑧⑨⑩'[i] if i < 10 else f'({i + 1})'} {c}" for i, c in enumerate(ch))


def print_text(p: dict) -> str:
    """학습지에 찍을 글(_print_text) + M-06 12-19: 고르는 문제인데 글에 보기가 없으면 판 0 보기(ch)를 붙임."""
    t = _print_text(p)
    ch = (p.get("vers") or [{}])[0].get("ch")
    if "①" not in t and needs_choices(t, ch):
        t = t.rstrip() + " " + choices_text(ch)
    return t


def _print_text(p: dict) -> str:
    """학습지에 찍을 글. 원고 글(ws)이 다른 칸(개념 n · 몬스터 n · 위의 표 …)을 가리키면
    혼자 풀리게 다듬은 판 0 글(q)을 쓰고, 보기(①…)만 원고 글에서 붙임."""
    v0 = (p.get("vers") or [{}])[0]
    q = v0.get("q", "")
    ws = p.get("ws") or q
    # 문항 JSON 변환 때 ws 끝에 붙은 「[① … ④ …]」: 선택형이 아닌 문항엔 다음 문항 보기가 잘못 붙은 것,
    # 선택형인데 본문에 이미 ①…이 있으면 중복 → 지움. 선택형인데 본문에 보기가 없을 때만 괄호 없이 살림.
    m = re.search(r"\s*\[(①[^\]]*)\]\s*$", ws)
    if m:
        body = ws[:m.start()].rstrip()
        ws = body + " " + m.group(1) if v0.get("ch") and "①" not in body else body
    if not q or ws == q:
        return ws
    pats = BAN_ALONE + [r"몬스터\s*\d"]
    if any(re.search(pt, ws) and not re.search(pt, q) for pt in pats):
        if "①" in ws and "①" not in q:
            q = q.rstrip() + " " + ws[ws.index("①"):]
        return q
    return ws



def choice_missing(printed: list[dict]) -> list[dict]:
    """M-06 (12-19): 보기형(판에 ch 가 있는) 문항인데 학습지에 찍힌 글에 ① 이 없으면 ⛔ — 확인의 문 · 형성평가 · 몬스터 모두."""
    out = []
    for r in printed:
        if r.get("ch") and "①" not in (r.get("text") or ""):
            out.append(_f("⛔", "W9", f"{r['id']}: 보기형인데 학습지 글에 보기(①…)가 없음"))
    return out
