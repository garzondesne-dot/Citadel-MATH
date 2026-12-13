"""학생 입장 검증(2026-12-13) 반영: 원고 md 에서 학습지가 혼자 서는 데 필요한 칸을 문항 JSON 에 더한다.

    python tools/chasipack/fixes/mdsupp.py <옛 판 JSON 폴더> <원고 md 폴더> <새 판 폴더>

더하는 칸(옛 칸은 그대로):
  concepts[].rule   = [{t, ans}]  개념 절의 규칙 줄(표 · 목록 · 식 줄). 굵은 글 → 빈칸, defs 와 겹치는 줄은 뺌
  concepts[].pre    = 원고 ``` 그림 글(수직선 · 계산 틀 · 수 분류)
  concepts[].howto  = 「🔨 …」 방법 한 줄
  concepts[].talk   = 「💬 기호 톡」 첫 문장(기호 읽는 법)
  demos[]           = [{mon, q, a}]  몬스터마다 「따라 하기」(풀이 보임)
  recall[].a        = 원고 정답 절의 「지난 방 확인」 답
고치는 칸:
  vers[].sol  「절댓값의 차 N − N = 0, 절댓값이 큰 …의 부호 → 0」 → 「절댓값이 같고 부호가 다르므로 0」
"""
import json, os, re, sys, glob, shutil

BOLD = re.compile(r"\*\*(.+?)\*\*")


def clean(s: str) -> str:
    s = re.sub(r"`[^`]*`", "", s)
    return s.strip()


def blanks(s: str):
    ans = [a for a in BOLD.findall(s) if re.search(r"[가-힣]", a)]
    t = BOLD.sub(lambda m: "( 　 )" if re.search(r"[가-힣]", m.group(1)) else m.group(1), s)
    return clean(t), [clean(a) for a in ans]


def plain(s: str) -> str:
    return clean(BOLD.sub(r"\1", s))


# ── 원고 「🖼 그림 · 꼴 · …」 줄 → 그림 dict (문항 JSON 도구 mdparse.parse_fig 그대로) ──
from fractions import Fraction

FIG_RE = re.compile(r'🖼\s*그림\s*·\s*(\w+)\s*·\s*(.+)$')


def parse_fig(ln):
    """「🖼 그림 · plane · P:2,4 Q:-3,1 y=6/x」 → dict(kind, raw, pts{이름:[좌표]}, curves[])"""
    m = FIG_RE.search(ln)
    if not m:
        return None
    raw = re.sub(r'[`*]+\s*$', '', m.group(2)).strip()
    if m.group(1) == 'graph':
        parts = [x.strip() for x in raw.split(' · ')]
        name = re.match(r'(그래프 \S+)', parts[0]).group(1)
        xl, xm = parts[1][2:].rsplit(':', 1)
        yl, ym = parts[2][2:].rsplit(':', 1)
        pts = [tuple(Fraction(v) for v in t.split(',')) for t in parts[3].split()]
        return dict(kind='graph', name=name, title=parts[0][len(name):].strip(), xlab=xl, xmax=int(xm), ylab=yl, ymax=int(ym),
                    pts=[[str(a), str(b)] for a, b in pts], raw=raw)
    if m.group(1) == 'hist':  # 4층: 「캡션 · x=이름(단위):시작,계급의크기 · y=이름:최댓값:눈금 · 도수들 · 다각형 · 막대없음 · 값」
        parts = [x.strip() for x in raw.split(' · ')]
        xm = re.fullmatch(r'x=(.+):([-\d.]+),([\d.]+)', parts[1])
        ym = re.fullmatch(r'y=(.+):([\d.]+):([\d.]+)', parts[2])
        return dict(kind='hist', cap=parts[0], xlab=xm.group(1), x0=xm.group(2), w=xm.group(3), ylab=ym.group(1), ymax=ym.group(2),
                    tick=ym.group(3), freqs=parts[3].split(), flags=parts[4:], raw=raw)
    if m.group(1) == 'box':  # M3 7층: 「캡션 · 최소,최대,눈금 · 이름:최솟값,Q1,중앙값,Q3,최댓값 …」(이름 _ = 띄어쓰기)
        parts = [x.strip() for x in raw.split(' · ')]
        lo, hi, tick = parts[1].split(',')
        series = []
        for t in parts[2].split():
            nm, vs = t.rsplit(':', 1)
            series.append(dict(name=nm.replace('_', ' '), five=vs.split(',')))
        return dict(kind='box', cap=parts[0], lo=lo, hi=hi, tick=tick, series=series, raw=raw)
    if m.group(1) == 'scatter':  # M3 7층: 「캡션 · x=이름(단위):최소,최대,눈금 · y=… · x,y x,y …」
        parts = [x.strip() for x in raw.split(' · ')]
        xm = re.fullmatch(r'x=(.+):([-\d.]+),([-\d.]+),([\d.]+)', parts[1])
        ym = re.fullmatch(r'y=(.+):([-\d.]+),([-\d.]+),([\d.]+)', parts[2])
        return dict(kind='scatter', cap=parts[0], xlab=xm.group(1), xlo=xm.group(2), xhi=xm.group(3), xtick=xm.group(4),
                    ylab=ym.group(1), ylo=ym.group(2), yhi=ym.group(3), ytick=ym.group(4),
                    pts=[t.split(',') for t in parts[3].split()], raw=raw)
    if m.group(1) == 'geo':  # 3층: 「캡션 · A:x,y:방향 … · seg:A-B dash:… ray:… line:… ang:P-O-Q tick:… · 점없음 · 크게」
        parts = [x.strip() for x in raw.split(' · ')]
        cap, pts, elems, flags = parts[0], {}, [], []
        for p in parts[1:]:
            toks = p.split()
            # 이름표에 괄호 · − · ² 같은 글자도 허용(12-14 M3 원고: 「~(20_−_x)」 「~r_−_h」 가 있으면 점 줄 전체를 버렸음)
            if toks and all(re.match(r'^[_~]?[^\s:]+:[-\d.]+,[-\d.]+(:\w+)?$', t) for t in toks):
                for t in toks:
                    nm, xy = t.split(':', 1)
                    xs = xy.split(':')
                    pts[nm] = xs[0].split(',') + ([xs[1]] if len(xs) > 1 else [])
            elif toks and all(re.match(r'^(seg|dash|ray|line|ang|tick|arc|cir|ell):', t) for t in toks):
                elems += [t.split(':', 1) for t in toks]
            else:
                flags.append(p)
        return dict(kind='geo', cap=cap, pts=pts, elems=elems, flags=flags, raw=raw)
    pts, curves = {}, []
    for tok in raw.split():
        pm = re.match(r'^([A-Z][A-Za-z0-9\']*):(.+)$', tok)
        if pm:
            pts[pm.group(1)] = pm.group(2).split(',')
        else:
            curves.append(tok)
    return dict(kind=m.group(1), raw=raw, pts=pts, curves=curves)



def table_rows(lines):
    rows = [[c.strip() for c in l.strip().strip("|").split("|")] for l in lines]
    rows = [r for r in rows if not all(re.fullmatch(r":?-{2,}:?", c) for c in r)]
    if len(rows) < 2:
        return []
    head, body = rows[0], rows[1:]
    out = []
    # 첫 칸이 「×」 같은 곱셈표 · 칸이 4개 넘는 값 표(x | 1 | 2 | 3 …)는 표 그대로(그림 글)
    if head[0] in ("×", "x", "+", "") or len(head) >= 4:
        return None
    for r in body:
        if len(r) >= 3 and head[-1].strip() in ("예", "답"):
            out.append(f"{r[0]} → {r[1]}　예 {r[2]}" if head[-1].strip() == "예" else f"{r[0]} → {r[1]} = {r[2]}")
        elif len(r) >= 2:
            out.append(" → ".join(r))
    return out


def concept_sections(md: str):
    secs = {}
    for m in re.finditer(r"^## 📖 개념 \d+ · .*?`([MC]\d-\d-\w+-K\d+)`\n(.*?)(?=^## )", md, re.S | re.M):
        secs[m.group(1)] = m.group(2)
    return secs


def parse_concept(body: str, defs_text: list[str]):
    rule, pre, howto, talk, figs = [], [], None, None, []
    lines = body.split("\n")
    i = 0
    skip = False
    while i < len(lines):
        l = lines[i]
        s = l.strip()
        s = re.sub(r"^([💬⚠🔨])\s*\*\*", r"**\1 ", s)   # C 권: 「💬 **기호 톡**」 · 「⚠ **함정**」 꼴
        s = re.sub(r"^\*\*([💬⚠🔨]) +", r"**\1 ", s)
        if s.startswith("```"):
            j = i + 1
            blk = []
            while j < len(lines) and not lines[j].strip().startswith("```"):
                blk.append(lines[j].rstrip())
                j += 1
            pre.append("\n".join(blk))
            i = j + 1
            continue
        if l.startswith("|"):
            j = i
            tl = []
            while j < len(lines) and lines[j].strip().startswith("|"):
                tl.append(lines[j])
                j += 1
            tr = table_rows(tl)
            if tr is None:
                pre.append("\n".join(x.strip() for x in tl if not re.fullmatch(r"\|[\s:|-]+\|", x.strip())))
            else:
                rule += tr
            i = j
            continue
        md_ = re.match(r"^\*\*([^*]{1,20})\*\*\s*—\s*(.+)$", s)
        if md_ and not re.match(r"^[💬⚠🔨⭕]", md_.group(1)) and md_.group(1).strip() not in ("문장을 등식으로",):
            # 「**방정식** — 뜻」 꼴 정의 줄(12-13 M1 2층 학생 검증: 16방 방정식 · 해 · 항등식 뜻이 학습지에 없음)
            rule.insert(sum(1 for r in rule if r.startswith("**")), f"**{md_.group(1).strip()}** — {md_.group(2).strip()}")
            i += 1
            continue
        if s.startswith("<") and re.search(r"</\w+>\s*$", s):
            # 원고 HTML 캡션 줄(<p style=…>설명</p>) → 앞 그림의 캡션(12-13 M3 학생 검증: 태그가 글자로 찍힘)
            cap = re.sub(r"<[^>]+>", "", s).strip()
            if figs and cap:
                figs[-1]["cap"] = cap
            elif cap:
                rule.append(cap)
            i += 1
            continue
        if "🖼" in s:
            fg = parse_fig(s)
            if fg:
                figs.append(fg)
            i += 1
            continue
        if s.startswith("**🔨"):
            howto = plain(re.sub(r"^\*\*🔨\s*", "", s).replace("**", "", 1)) if False else plain(s.replace("🔨", "").strip())
            howto = re.sub(r"^\s*", "", howto)
            i += 1
            continue
        if s.startswith("**💬 기호 톡**"):
            t = plain(s.replace("**💬 기호 톡**", "")).lstrip("— ").strip()
            talk = re.split(r"(?<=[.다])\s", t)[0]
            i += 1
            continue
        if s.startswith("**💬") or s.startswith("**⚠") or s.startswith("⭕"):
            skip = s.startswith("**⚠")
            i += 1
            continue
        if s.startswith(">"):
            i += 1
            continue
        if skip and s.startswith("- "):
            i += 1
            continue
        skip = False
        fb = re.fullmatch(r"\*\*([^*]+=[^*]+)\*\*", s)
        if fb:   # 줄 전체가 굵은 공식 → 등호 오른쪽만 빈칸(32방 「( )」 만 찍히던 것)
            lhs, rhs = fb.group(1).rsplit("=", 1)
            rule.append(f"{lhs.strip()} = **{rhs.strip()}**")
            i += 1
            continue
        if re.match(r"^(- |\d+\. )", s) or l.startswith("　") or l.startswith("  ") or (re.search(r"[=→<>]", s) and not re.search(r"라고 한다|이다\.$", s) and s and not s.startswith("**")):
            if s:
                rule.append(re.sub(r"^- ", "", s))
        i += 1
    # 정의 문장과 같은 줄은 뺌
    norm = lambda x: re.sub(r"^\d+\.\s*", "", re.sub(r"\(\s*[　 ]*\s*\)", "", x)).replace(" ", "")[:14]
    dt = [norm(d) for d in defs_text]
    out, drop = [], []
    for r in rule:
        t, a = blanks(r)
        key = norm(t)
        hit = [j for j, d in enumerate(dt) if key and key == d]
        if hit:
            if re.match(r"^\d+\.\s", r):   # 번호 붙은 단계 줄은 제자리에 두고 정의 쪽을 뺌(M3-16 2단계가 맨 앞으로 감)
                drop += hit
            else:
                continue
        out.append({"t": t, "ans": a})
    return out[:6], pre, howto, talk, figs, drop


def demos(md: str):
    res = []
    for m in re.finditer(r"^## 👾 몬스터 (\d+) .*?\n(.*?)(?=^## )", md, re.S | re.M):
        lines = m.group(2).split("\n")
        for i, l in enumerate(lines):
            if l.strip().startswith("**따라 하기**"):
                q = l.strip()[len("**따라 하기**"):].strip()
                a = []
                for x in lines[i + 1:]:
                    if not x.strip() or x.strip().startswith("**"):
                        break
                    a.append(plain(x))
                if not a and " → " in q:
                    q, rest = q.split(" → ", 1)
                    a = ["→ " + plain(rest)]
                res.append({"mon": int(m.group(1)), "q": plain(q), "a": a})
                break
    return res


def recall_ans(md: str):
    m = re.search(r"^- 지난 방 확인:\s*(.+)$", md, re.M)
    return plain(m.group(1)) if m else None


SOL0 = re.compile(r"절댓값의 차 (\S+) − \1 = 0, 절댓값이 큰 \S+ ?의 부호 → 0")


def main(src, mddir, dst):
    os.makedirs(dst, exist_ok=True)
    mds = {}
    for f in glob.glob(os.path.join(mddir, "*.md")):
        m = re.match(r"([MC]\d-\d-\w+) ", os.path.basename(f))
        if m:
            mds[m.group(1)] = open(f, encoding="utf-8").read()
    report = []
    rooms = []
    for f in sorted(glob.glob(os.path.join(src, "*.json"))):
        name = os.path.basename(f)
        if "전체" in name:
            continue
        d = json.load(open(f, encoding="utf-8"))
        rid = d.get("room")
        md = mds.get(rid)
        if md is None:
            json.dump(d, open(os.path.join(dst, name), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
            rooms.append(d)
            continue
        secs = concept_sections(md)
        for c in d.get("concepts", []):
            body = secs.get(c["id"])
            if not body:
                report.append(f"{c['id']}: 원고 개념 절 못 찾음")
                continue
            dtx = [x["t"] for x in (c.get("defs") or [])]
            rule, pre, howto, talk, figs, drop = parse_concept(body, dtx)
            if drop and c.get("defs"):
                c["defs"] = [x for j, x in enumerate(c["defs"]) if j not in drop]
            c["rule"], c["pre"], c["howto"], c["talk"] = rule, pre, howto, talk
            for k in ("def", "lead"):   # 옛 개념 정의 칸에 그림 줄이 들어간 것(M3-4-21 · M3-5-26) → 빼고 그림으로
                if str(c.get(k) or "").lstrip().startswith("🖼"):
                    c[k] = None
            if c.get("defs"):
                c["defs"] = [x for x in c["defs"] if not str(x.get("t", "")).lstrip().startswith("🖼")]
            c["figs"] = [{k: v for k, v in f.items() if k != "raw"} | {"raw": f.get("raw")} for f in figs]
            report.append(f"{c['id']}: 규칙 {len(rule)} · 그림 {len(pre)} · 방법 {'○' if howto else '-'} · 기호 톡 {'○' if talk else '-'}")
        d["demos"] = demos(md)
        ra = recall_ans(md)
        if ra and d.get("recall"):
            rc = d["recall"]
            for r in (rc if isinstance(rc, list) else [rc]):
                if isinstance(r, dict):
                    r["a"] = ra
        n = 0
        for p in d.get("problems", []):
            for v in p.get("vers", []):
                s = v.get("sol") or ""
                s2 = SOL0.sub("절댓값이 같고 부호가 다르므로 0", s)
                if s2 != s:
                    v["sol"] = s2
                    n += 1
        report.append(f"{rid}: 따라 하기 {len(d['demos'])} · 전시 정답 {'○' if ra else '-'} · 해설 고침 {n}")
        json.dump(d, open(os.path.join(dst, name), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        rooms.append(d)
    whole = [x for x in glob.glob(os.path.join(src, "*전체.json"))]
    if whole:
        w = json.load(open(whole[0], encoding="utf-8"))
        byid = {r["room"]: r for r in rooms}
        w["rooms"] = [byid.get(r.get("room"), r) for r in w["rooms"]]
        json.dump(w, open(os.path.join(dst, os.path.basename(whole[0])), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    for extra in glob.glob(os.path.join(src, "*.tar.gz")):
        shutil.copy(extra, dst)
    print("\n".join(report))


if __name__ == "__main__":
    main(*sys.argv[1:4])
