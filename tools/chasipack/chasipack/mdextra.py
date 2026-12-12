"""수업용 보충 — 원고 md 에서 학습지 개념 단 · 따라 하기 · 장면 · 전시 확인(전부 + 정답)을 읽는다.

문항 JSON 에는 개념 정의 글(FT2 「개념 def 빈칸」) · 따라 하기 · 장면이 없어서, 기본 학습지는
「📘 개념 이름 + 💬」 만 찍혔다. 실제 수업(기초 학생)에서는 개념 단이 비면 쓸 수 없으므로,
「수업용」 상자를 켜면 원고 md 를 같이 읽어 판형 규칙 R3 · R4 대로 채운다.

- 원고 md 폴더 = 환경 변수 CHASIPACK_MD (방 파일 이름이 「C2-3-28 유리식.md」 처럼 방 코드로 시작).
- 개념 글의 **굵은 말** 은 학습지에서 빈칸 ( ① ) 이 되고 정답 별책에 답으로 나간다(R4 빈칸 정의).
- 원고 글은 우리 집필 원고(독자 창작)만 읽는다. 출판사 글은 어디에서도 읽지 않는다.
"""
from __future__ import annotations

import os
import re

MD_DIR = os.environ.get("CHASIPACK_MD", "")


def _find(rid: str, md_dir: str) -> str | None:
    if not md_dir or not os.path.isdir(md_dir):
        return None
    for root, _, files in os.walk(md_dir):
        for f in sorted(files):
            if f.startswith(rid + " ") and f.endswith(".md"):
                return os.path.join(root, f)
    return None


def _sections(text: str) -> list[tuple[str, list[str]]]:
    out, cur, buf = [], None, []
    for line in text.splitlines():
        if line.startswith("## "):
            if cur is not None:
                out.append((cur, buf))
            cur, buf = line[3:].strip(), []
        elif cur is not None:
            buf.append(line)
    if cur is not None:
        out.append((cur, buf))
    return out


def _clean(s: str) -> str:
    s = re.sub(r"`[^`]*`", "", s)
    return s.strip()


def read(rid: str, md_dir: str | None = None) -> dict | None:
    path = _find(rid, md_dir if md_dir is not None else MD_DIR)
    if not path:
        return None
    text = open(path, encoding="utf-8").read()
    res = {"path": os.path.basename(path), "mon_title": {}, "concepts": {}, "follow": {}, "recall": [], "recall_a": [], "scene": "", "said": []}
    for head, lines in _sections(text):
        m = re.match(r"📖 개념 (\d+) · (.+?)\s*`([^`]+)`", head)
        if m:
            c = {"body": [], "ex": "", "easy": [], "trap": ""}
            for l in lines:
                l = l.rstrip()
                if l.startswith("- "):
                    c["body"].append(_clean(l[2:]))
                elif l.startswith("**예**"):
                    c["ex"] = _clean(l[len("**예**"):])
                elif l.startswith("💬"):
                    c["easy"].append(_clean(re.sub(r"^💬\s*\*\*[^*]+\*\*\s*—\s*", "", l)))
                elif l.startswith("⚠"):
                    c["trap"] = _clean(re.sub(r"^⚠\s*\*\*[^*]+\*\*\s*—\s*", "", l))
            res["concepts"][m.group(3).strip()] = c
            continue
        m = re.match(r"👾 몬스터 (\d+)", head)
        if m:
            mt = re.match(r"👾 몬스터 \d+ · \((.*)\)\s*(`[^`]*`)?\s*$", head)
            if mt:
                res["mon_title"][int(m.group(1))] = mt.group(1).strip()
            for i, l in enumerate(lines):
                if l.startswith("**따라 하기**"):
                    q = _clean(l[len("**따라 하기**"):])
                    a = ""
                    for l2 in lines[i + 1:i + 4]:
                        if l2.strip().startswith("→"):
                            a = l2.strip()[1:].strip().replace("**", "")
                            break
                    res["follow"][int(m.group(1))] = {"q": q, "a": a}
                    break
            continue
        if head.startswith("🚪 방 입구"):
            in_recall = False
            for l in lines:
                s = l.strip()
                if s.startswith("**장면 1.**") and not res["scene"]:
                    res["scene"] = _clean(s[len("**장면 1.**"):])
                elif s.startswith(">") and len(res["said"]) < 2 and "공식 선생님" not in s:
                    res["said"].append(_clean(s[1:]).replace("**", ""))
                elif s.startswith("**🔁 지난 방 확인**"):
                    in_recall = True
                elif in_recall and re.match(r"[①②③④⑤]", s):
                    res["recall"].append(s)
                elif in_recall and s.startswith("#"):
                    in_recall = False
            continue
        if head.startswith("정답"):
            for l in lines:
                s = l.strip()
                if s.startswith("- 지난 방 확인:"):
                    body = s[len("- 지난 방 확인:"):].strip()
                    res["recall_a"] = [p.strip() for p in re.split(r"(?=[①②③④⑤])", body) if p.strip()]
    return res


BOLD = re.compile(r"\*\*([^*]+)\*\*")


def blanks(lines: list[str], start: int = 1) -> tuple[list[str], list[str], int]:
    """**굵은 말** → 빈칸 「( ① 　　 )」. (빈칸 글들, 답들, 다음 번호)"""
    nums = "①②③④⑤⑥⑦⑧⑨⑩⑪⑫⑬⑭⑮⑯⑰⑱⑲⑳"
    out, ans, n = [], [], start
    for l in lines:
        def rep(m):
            nonlocal n
            if re.search(r"[=/]", m.group(1)):     # 공식 · 식은 빈칸으로 만들지 않고 그대로 보여 줌(기초 학생)
                return m.group(1)
            ans.append(f"{nums[n - 1] if n <= 20 else n} {m.group(1)}")
            s = f"( {nums[n - 1] if n <= 20 else n} 　　　 )"
            n += 1
            return s
        out.append(BOLD.sub(rep, l))
    return out, ans, n


def plain(s: str) -> str:
    return BOLD.sub(lambda m: m.group(1), s or "")
