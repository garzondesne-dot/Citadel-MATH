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


def table_rows(lines):
    rows = [[c.strip() for c in l.strip().strip("|").split("|")] for l in lines]
    rows = [r for r in rows if not all(re.fullmatch(r":?-{2,}:?", c) for c in r)]
    if len(rows) < 2:
        return []
    head, body = rows[0], rows[1:]
    out = []
    # 첫 칸이 「×」 같은 곱셈표는 그림 글로
    if head[0] in ("×", "x", "+"):
        return None
    for r in body:
        if len(r) >= 3 and head[-1].strip() in ("예", "답"):
            out.append(f"{r[0]} → {r[1]}　예 {r[2]}" if head[-1].strip() == "예" else f"{r[0]} → {r[1]} = {r[2]}")
        elif len(r) >= 2:
            out.append(" → ".join(r))
    return out


def concept_sections(md: str):
    secs = {}
    for m in re.finditer(r"^## 📖 개념 \d+ · .*?`(M\d-\d-\w+-K\d+)`\n(.*?)(?=^## )", md, re.S | re.M):
        secs[m.group(1)] = m.group(2)
    return secs


def parse_concept(body: str, defs_text: list[str]):
    rule, pre, howto, talk = [], [], None, None
    lines = body.split("\n")
    i = 0
    skip = False
    while i < len(lines):
        l = lines[i]
        s = l.strip()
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
        if re.match(r"^(- |\d+\. )", s) or l.startswith("　") or l.startswith("  ") or (re.search(r"[=→<>]", s) and not re.search(r"라고 한다|이다\.$", s) and s and not s.startswith("**")):
            if s:
                rule.append(re.sub(r"^- ", "", s))
        i += 1
    # 정의 문장과 같은 줄은 뺌
    norm = lambda x: re.sub(r"^\d+\.\s*", "", re.sub(r"\(\s*[　 ]*\s*\)", "", x)).replace(" ", "")[:14]
    dt = [norm(d) for d in defs_text]
    out = []
    for r in rule:
        t, a = blanks(r)
        key = norm(t)
        if any(key and key == d for d in dt):
            continue
        out.append({"t": t, "ans": a})
    return out[:6], pre, howto, talk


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
        m = re.match(r"(M\d-\d-\w+) ", os.path.basename(f))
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
            rule, pre, howto, talk = parse_concept(body, dtx)
            c["rule"], c["pre"], c["howto"], c["talk"] = rule, pre, howto, talk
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
