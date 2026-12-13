"""C2 원고 빈틈 채우기(2026-12-14): 원고 md 에 새로 쓴 공식 정의 문장(「…을 **X**(이)라고 한다.」)을
개념 정의 칸(defs)으로 올린다. mdsupp.py 다음에 돌린다. 문항 · 정답은 건드리지 않는다.

    python tools/chasipack/fixes/mddefs.py <mdsupp 결과 폴더> <개념 id,…>

- 고른 개념의 rule 가운데 「라고 한다. / 이라 한다. / 라 하고 … 나타낸다.」 로 끝나고 빈칸 답이 있는 줄을
  defs 맨 앞으로 옮긴다(이미 같은 줄이 defs 에 있으면 rule 에서만 뺀다).
- defs 가 비어 있던 개념도 된다. def(옛 한 줄 칸)는 첫 defs 문장으로 맞춘다.
- 오늘 정리가 defs 를 먼저 읽으므로, 예: 21방 「귀류법 :」 옆에 서로소 뜻만 찍히던 것을 바로잡는다.
"""
import glob, json, os, re, sys

DEF_END = re.compile(r"(라고 한다|이라 한다|라 한다|라 하고 .+ 나타낸다)\.\s*$")


def main(folder, ids):
    want = set(ids.split(","))
    hit = set()
    for f in sorted(glob.glob(os.path.join(folder, "*.json"))):
        if "전체" in f:
            continue
        d = json.load(open(f, encoding="utf-8"))
        ch = False
        for c in d.get("concepts", []):
            if c["id"] not in want:
                continue
            defs = list(c.get("defs") or [])
            keep, up = [], []
            for r in c.get("rule") or []:
                if r.get("ans") and DEF_END.search(r["t"]):
                    up.append(r)
                else:
                    keep.append(r)
            if not up:
                print(f"{c['id']}: 올릴 정의 문장 없음")
                continue
            old = {x["t"] for x in defs}
            c["defs"] = [r for r in up if r["t"] not in old] + defs
            c["rule"] = keep
            c["def"], c["def_ans"] = c["defs"][0]["t"], c["defs"][0]["ans"]
            hit.add(c["id"])
            ch = True
            print(f"{c['id']}: 정의 {len(up)} 올림 → defs {len(c['defs'])} · rule {len(keep)}")
        if ch:
            json.dump(d, open(f, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
            rooms = {d["room"]: d}
            for w in glob.glob(os.path.join(folder, "*전체.json")):
                wd = json.load(open(w, encoding="utf-8"))
                wd["rooms"] = [rooms.get(r.get("room"), r) for r in wd["rooms"]]
                json.dump(wd, open(w, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    miss = want - hit
    if miss:
        print("못 찾음:", ",".join(sorted(miss)))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
