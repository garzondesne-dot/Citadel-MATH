"""시간 나눔 전 조합 검사: 186방 × (1·2·3시간 × 몇 시간째) × 유제 있음/없음 = 2,232팩.

PDF 없이 assemble + 검사 V 만 돈다. ⛔ 가 하나라도 있으면 끝 상태 1.
    python tools/chasipack/tests/sweep/hours.py [--src 문항JSON]
"""
import argparse, collections, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))
from chasipack import assemble, checks, command, source  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("--src", default=os.environ.get("CHASIPACK_SRC", "/mnt/project-files/문항JSON"))
a = ap.parse_args()
store = source.load(a.src)
rooms = [r for r in sorted(store.rooms) if not r.split("-")[-1].isalpha()]
n = 0; blocks = collections.Counter(); where = []
for r in rooms:
    for hours in (1, 2, 3):
        for hour in range(1, hours + 1):
            for opt in ("유제 넣고", "유제 빼고"):
                text = f"{r} 기본 {hours}시간 {hour}시간째 {opt}"
                sel = command.parse(text, store)
                pack = assemble.build(store, sel)
                fs = [f for f in checks.run(store, pack, {}) if f["level"] == "⛔"]
                n += 1
                for f in fs:
                    blocks[f["code"]] += 1
                    if len(where) < 40:
                        where.append(f"{text} · {f['code']} · {f.get('where','')} · {f['msg'][:80]}")
print(f"방 {len(rooms)} · 팩 {n} · ⛔ {sum(blocks.values())} {dict(blocks)}")
for w in where:
    print("  ", w)
sys.exit(1 if blocks else 0)
