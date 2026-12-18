"""📱 학생 폰 미리보기(12-19): 웹 게임 엔진(개선판)의 실제 문제 · 입력 화면을 make. 에 /play/ 로 싣기.
python web/build_play.py <out 폴더(site/public)>   (build_web.py 가 끝에 부름)
엔진 원본 = 프로젝트 파일 게임엔진/시안-20261214 (CHASIPACK_ENGINE 로 바꿈). 원본은 고치지 않고, 복사본에만
「?preview=<문항 id>」 자리를 덧붙임: 방 문항은 make. 의 /api/rooms 로 받고(잠금 쿠키), 그 문항 하나만 싸움으로 보여 줌.
문제를 다 풀면 새 숫자로 다시. 입력 사다리는 엔진 그대로 ?input=1~4."""
import os, shutil, sys

ENG = os.environ.get("CHASIPACK_ENGINE", "/mnt/project-files/게임엔진/시안-20261214")
FILES = ["game.html", "ui/app.js", "ui/game.css", "ui/pxshadow.css", "data/rdun.json", "data/rdun-boss.json",
         "art/hero/hero-sword-v7.webp", "art/heroes/hero-sage-v7.webp", "art/seal/seal-D-cage.webp", "art/seal/seal-D-lock.webp"]
DIRS = ["engine", "vendor", "fonts", "art/rdun"]

PATCH = [  # (파일, 찾을 글, 바꿀 글) — 찾는 글이 없으면 멈춤(엔진이 바뀐 것)
    ("ui/app.js", "  S.ports = createPorts({});",
     "  const PV = qs.get('preview');   // 📱 차시팩 make. 미리보기(build_play.py 가 덧붙임)\n"
     "  S.ports = createPorts(PV ? { rooms: { load: (id) => fetch('../api/rooms?ids=' + encodeURIComponent(id), { credentials: 'same-origin' })"
     ".then((r) => r.json()).then((j) => { const x = (j.rooms || []).find((y) => y.room === id); if (!x) throw new Error(j.error || '방 없음'); return x; }) } } : {});"),
    ("ui/app.js", "  S.si = 0;\n",
     "  S.si = 0;\n"
     "  if (PV) {   // 그 문항 하나만: 싸움 한 칸 + 끝(풀면 새 숫자로 다시)\n"
     "    const st = S.plan.steps.find((x) => x.items && x.items.some((it) => it.id === PV));\n"
     "    if (!st) { document.body.innerHTML = '<p style=\"padding:24px;font:16px sans-serif\">이 문항은 앱 싸움 화면에 나오지 않는 칸이에요.</p>'; return; }\n"
     "    st.items = st.items.filter((it) => it.id === PV); st.hp = st.items.length; st.chest = null; st.layer = st.layer || '🌱';\n"
     "    S.plan.steps = [st, { kind: 'result' }];\n"
     "  }\n"),
    ("ui/app.js", "function next() {\n",
     "function next() {\n  if (qs.get('preview')) { const u = new URL(location.href); u.searchParams.set('seed', String(Math.floor(Math.random() * 1e9))); location.replace(u.toString()); return; }\n"),
    ("game.html", '<a class="pill back" href="./"', '<a class="pill back" href="javascript:void(0)" style="visibility:hidden"'),
]


def main(out):
    dst = os.path.join(out, "play")
    if not os.path.isdir(ENG):
        print("게임 엔진 폴더 없음 → 📱 미리보기 빼고 만듦:", ENG); return
    shutil.rmtree(dst, ignore_errors=True)
    for f in FILES:
        os.makedirs(os.path.dirname(os.path.join(dst, f)), exist_ok=True)
        shutil.copy(os.path.join(ENG, f), os.path.join(dst, f))
    for d in DIRS:
        shutil.copytree(os.path.join(ENG, d), os.path.join(dst, d))
    for f, a, b in PATCH:
        p = os.path.join(dst, f); s = open(p, encoding="utf-8").read()
        if s.count(a) != 1:
            sys.exit(f"build_play: {f} 에서 「{a[:40]}」 를 정확히 한 번 못 찾음 — 엔진이 바뀜, PATCH 고칠 것")
        open(p, "w", encoding="utf-8").write(s.replace(a, b))
    n = sum(len(fs) for _, _, fs in os.walk(dst))
    print(f"📱 미리보기 엔진 {n} 파일 → {dst}")


if __name__ == "__main__":
    main(sys.argv[1])
