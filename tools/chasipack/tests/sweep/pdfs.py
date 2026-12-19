"""186방 학습지 · 정답 · 교사용 PDF 를 실제로 찍고 W 검사까지(시간이 걸림, 병렬).

    python tools/chasipack/tests/sweep/pdfs.py --out /tmp/cp-sweep [--jobs 4] [--hour 1]
결과: 방마다 상태 · 쪽수 · ⛔ 목록, 끝에 쪽수 분포. ⛔ 또는 실패가 있으면 끝 상태 1.
"""
import argparse, collections, json, os, sys
from concurrent.futures import ProcessPoolExecutor
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))
from chasipack import make, source  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("--src", default=os.environ.get("CHASIPACK_SRC", "/mnt/project-files/문항JSON"))
ap.add_argument("--out", required=True)
ap.add_argument("--jobs", type=int, default=4)
ap.add_argument("--hour", default="")
a = ap.parse_args()


def one(r):
    out = os.path.join(a.out, r)
    cmd = f"{r} 기본 {a.hour + '시간째 ' if a.hour else ''}계속"
    try:
        res = make.make(cmd, a.src, out)
    except Exception as e:  # noqa: BLE001
        return r, "error", 0, [repr(e)[:200]]
    bl = [f"{f['code']} {f['msg'][:90]}" for f in res["findings"] if f["level"] == "⛔"]
    return r, res["status"], res["info"].get("main_pages", res["info"].get("pages", 0)), bl


store = source.load(a.src)
rooms = [r for r in sorted(store.rooms) if not r.split("-")[-1].isalpha()]
pages = collections.Counter(); bad = []
with ProcessPoolExecutor(a.jobs) as ex:
    for r, st, pg, bl in ex.map(one, rooms):
        pages[pg] += 1
        if st != "done" or bl:
            bad.append((r, st, bl))
print(f"방 {len(rooms)} · 쪽수 {dict(sorted(pages.items()))} · 문제 {len(bad)}")
for b in bad:
    print("  ", json.dumps(b, ensure_ascii=False))
sys.exit(1 if bad else 0)
