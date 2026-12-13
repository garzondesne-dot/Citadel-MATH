#!/usr/bin/env python3
"""차시팩 만들기 — 채팅 명령 한 줄로.

  python tools/chasipack/make.py "M1-1-02 기본"
  python tools/chasipack/make.py "M1-1-02 몬스터 1,2 소레이드 열쇠 켜고 OX 지난 켜고 계속"
  python tools/chasipack/make.py --check-all          # 186방 기본 세트를 검사만(PDF 없이)

환경 변수(또는 옵션): CHASIPACK_SRC = 문항 JSON 폴더 · CHASIPACK_OUT = 결과 폴더 · CHASIPACK_FONTS = Pretendard 폴더
"""
from __future__ import annotations

import argparse
import collections
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from chasipack import assemble, checks, command, dungeon, make, source  # noqa: E402

DEF_SRC = os.environ.get("CHASIPACK_SRC", "/mnt/project-files/문항JSON")
DEF_OUT = os.environ.get("CHASIPACK_OUT", "/mnt/project-files/차시팩/만든 것")
DEF_FONTS = os.environ.get("CHASIPACK_FONTS") or next(
    (d for d in map(os.path.expanduser, ("~/.fonts/pretendard-ttf", "~/.fonts/pretendard")) if os.path.isdir(d)), "")   # .ttf 먼저(.otf 는 Type3 로 박힘)


def check_all(src: str) -> int:
    st = source.load(src)
    rows = []
    tot = collections.Counter()
    for rid in st.order:
        if st.is_castle(rid):
            continue
        sel = command.parse(rid, st)
        p = assemble.build(st, sel)
        d, how = dungeon.choose("auto", 1, {}, None)
        p["dungeon"] = dungeon.place(p, d, how, 1)
        fs = checks.run(st, p, {})
        nb = sum(1 for f in fs if f["level"] == "⛔")
        nw = sum(1 for f in fs if f["level"] == "⚠")
        tot["rooms"] += 1
        tot["ok" if nb == 0 and nw == 0 else ("warn" if nb == 0 else "block")] += 1
        first = next((f for f in fs if f["level"] == "⛔"), None) or next((f for f in fs if f["level"] == "⚠"), None)
        rows.append(f"| {rid} | {nb} | {nw} | {p['est']:g} | {(first or {}).get('code', '')} {(first or {}).get('msg', '')[:70]} |")
    print("| 방 | ⛔ | ⚠ | 분 | 첫 문제 |\n|---|---|---|---|---|")
    print("\n".join(rows))
    print(f"\n방 {tot['rooms']} · 깨끗 {tot['ok']} · ⚠만 {tot['warn']} · ⛔ {tot['block']}")
    return 0


def main():
    ap = argparse.ArgumentParser(description="차시팩 만들기")
    ap.add_argument("command", nargs="?", help="예: \"M1-1-02 기본\"")
    ap.add_argument("--src", default=DEF_SRC)
    ap.add_argument("--out", default=DEF_OUT)
    ap.add_argument("--fonts", default=DEF_FONTS)
    ap.add_argument("--check-all", action="store_true")
    a = ap.parse_args()
    if a.check_all:
        return check_all(a.src)
    if not a.command:
        ap.print_help()
        return 2
    r = make.make(a.command, a.src, a.out, a.fonts)
    print(open(r["files"]["검사 보고"], encoding="utf-8").read())
    print("결과 폴더:", r["folder"])
    return 0 if r["status"] == "done" else 1


if __name__ == "__main__":
    sys.exit(main())
