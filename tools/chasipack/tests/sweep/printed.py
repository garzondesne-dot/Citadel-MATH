"""학습지 HTML 을 찍어(PDF 없이) 찍힌 글 검사: 보기형인데 ① 없음(W9) · STEP 💬 · 문장 전체 빈칸.

    python tools/chasipack/tests/sweep/printed.py [--src 문항JSON] [--all-hours]
--all-hours 면 2,232 시간판 전부, 아니면 186방 1시간째.
"""
import argparse, collections, os, re, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))
from chasipack import assemble, checks, command, dungeon, render, source  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("--src", default=os.environ.get("CHASIPACK_SRC", "/mnt/project-files/문항JSON"))
ap.add_argument("--all-hours", action="store_true")
a = ap.parse_args()
store = source.load(a.src)
rooms = [r for r in sorted(store.rooms) if not r.split("-")[-1].isalpha()]
combos = [(h, k, o) for h in (1, 2, 3) for k in range(1, h + 1) for o in ("유제 넣고", "유제 빼고")] if a.all_hours else [(0, 1, "")]
cnt = collections.Counter(); where = []
for r in rooms:
    for hours, hour, opt in combos:
        text = f"{r} 기본" + (f" {hours}시간 {hour}시간째 {opt}" if hours else "")
        sel = command.parse(text, store)
        pack = assemble.build(store, sel)
        d, how = dungeon.choose(sel.dungeon, sel.seed, {}, None)
        pack["dungeon"] = dungeon.place(pack, d, how, sel.seed)
        html, printed = render.worksheet(pack)
        cnt["packs"] += 1
        for f in checks.choice_missing(printed):
            cnt["W9"] += 1
            if len(where) < 30:
                where.append(f"{text} · {f['msg']}")
        if "💬" in html:
            cnt["💬"] += 1
        for m in re.finditer(r'<div class="df">(.*?)</div>', html):
            body = re.sub(r"<[^>]+>", "", m.group(1)).strip()
            if body.startswith(("이것을", "이를")):
                cnt["이것을/이를"] += 1
print(dict(cnt))
for w in where:
    print("  ", w)
sys.exit(1 if cnt["W9"] else 0)
