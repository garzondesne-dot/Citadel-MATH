"""웹 화면(아티팩트) 묶음 만들기: python web/build_web.py <문항JSON 폴더> <out 폴더>

out/ index.html · py/chasipack/*.py(엔진 그대로) · data/books.json(방 목록) · data/<판 폴더>.json · sprites/*.png
"""
import json, os, shutil, sys
HERE = os.path.dirname(os.path.abspath(__file__))
PKG = os.path.join(HERE, "..")
sys.path.insert(0, PKG)
from chasipack import source, webapi, dungeon  # noqa: E402

src, out = sys.argv[1], sys.argv[2]
# --api <폴더>: 정식 사이트용. 문항 원본(층 파일)은 화면 파일에 넣지 않고, 차시 묶음을 <폴더> 에 따로 만듦(비공개 KV 용)
API = sys.argv[sys.argv.index("--api") + 1] if "--api" in sys.argv else ""
REPO = os.path.abspath(os.path.join(PKG, "..", ".."))
shutil.rmtree(out, ignore_errors=True)
os.makedirs(os.path.join(out, "data")); shutil.copytree(os.path.join(os.path.dirname(os.path.abspath(__file__)), "fonts"), os.path.join(out, "fonts")); os.makedirs(os.path.join(out, "sprites")); os.makedirs(os.path.join(out, "py", "chasipack", "data"))
_cfg = os.environ.get("SITE_CFG", "/mnt/project-files/차시팩/사이트설정/site.json")
_app = json.load(open(_cfg, encoding="utf-8")).get("APP_ORIGIN", "") if os.path.exists(_cfg) else ""
with open(os.path.join(HERE, "index.html"), encoding="utf-8") as f:
    open(os.path.join(out, "index.html"), "w", encoding="utf-8").write(f.read().replace("__APP_ORIGIN__", _app).replace("__API_MODE__", "1" if API else ""))
for f in os.listdir(os.path.join(PKG, "chasipack")):
    if f.endswith(".py"):
        shutil.copy(os.path.join(PKG, "chasipack", f), os.path.join(out, "py", "chasipack", f[:-3] + ".txt"))   # 아티팩트는 .py 를 받지 않음
shutil.copy(os.path.join(PKG, "chasipack", "data", "dungeons.json"), os.path.join(out, "py", "chasipack", "data"))

st = source.load(src)
idx = json.loads(webapi.rooms_index(src))
NAMES = {"M1": "중학교 수학 1", "M2": "중학교 수학 2", "M3": "중학교 수학 3", "C1": "공통수학 1", "C2": "공통수학 2"}
books = {}
for fl, fs in st.floors.items():
    b = fl[:2]
    data = json.load(open(os.path.join(src, fs.folder, fs.file), encoding="utf-8"))
    for r in data.get("rooms", []):          # 드라이브 파일 id 는 웹에 싣지 않음
        if isinstance(r.get("src"), dict):
            r["src"].pop("drive_id", None)
    if not API:
        json.dump(data, open(os.path.join(out, "data", fs.folder + ".json"), "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
    from chasipack.units import GRADE, SUBJECT, UNIT, lesson_name
    bk = books.setdefault(b, {"id": b, "name": NAMES[b], "grade": GRADE[b], "subject": SUBJECT[b], "files": [], "floors": []})
    bk["files"].append({"folder": fs.folder, "file": fs.file, "size": 0 if API else os.path.getsize(os.path.join(out, "data", fs.folder + ".json"))})
    any_room = st.rooms[[r for r in st.order if r.startswith(fl + "-")][0]]
    rs = [dict(x, lesson=lesson_name(x["title"])) for x in idx if x["id"].startswith(fl + "-")]
    if API:   # 문항 글은 빼고 번호 · 수준만(글은 차시를 고르면 /api/rooms 로 받음)
        rs = [dict(x, mons=[dict(m, items=[{k: v for k, v in i.items() if k not in ("q", "qh")} for i in m["items"]]) for m in x["mons"]]) for x in rs]
    bk["floors"].append({"id": fl, "name": any_room.get("floor", fl), "unit": UNIT.get(fl, fl), "rooms": rs})
pyfiles = sorted(f[:-4] + ".py" for f in os.listdir(os.path.join(out, "py", "chasipack")) if f.endswith(".txt"))
json.dump(pyfiles, open(os.path.join(out, "data", "py.json"), "w"))
json.dump({"books": [books[k] for k in ("M1", "M2", "M3", "C1", "C2") if k in books]},
          open(os.path.join(out, "data", "books.json"), "w", encoding="utf-8"), ensure_ascii=False)

from PIL import Image  # noqa: E402
T = dungeon.table()
sheets = [(d["src"], d["cell"], d["rows"]) for d in T["dungeons"].values()] + [(b["src"], b["cell"], b["rows"]) for b in T["bossSheets"].values()]
for path, c, rows in sheets:
    im = Image.open(os.path.join(REPO, path)).convert("RGBA")
    base = os.path.splitext(os.path.basename(path))[0]
    for r in range(rows):
        cell = im.crop((0, r * c, c, r * c + c))
        cell.save(os.path.join(out, "sprites", f"{base}-{r}.webp"), "WEBP", lossless=True)
PYO = os.environ.get("PYODIDE_DIR", "/tmp/claude-0/pyo/package")   # npm pack pyodide@0.26.4
os.makedirs(os.path.join(out, "pyodide"))
for f in ("pyodide.js", "pyodide.asm.js", "pyodide.asm.wasm", "python_stdlib.zip", "pyodide-lock.json"):
    if f.endswith(".zip"):   # 아티팩트는 zip 파일을 받지 않음 → base64 글로 싣고 index.html 이 풀어 씀
        import base64
        open(os.path.join(out, "pyodide", "python_stdlib.b64.txt"), "w").write(base64.b64encode(open(os.path.join(PYO, f), "rb").read()).decode())
    else:
        shutil.copy(os.path.join(PYO, f), os.path.join(out, "pyodide", f))
if API:
    import subprocess
    subprocess.run([sys.executable, os.path.join(HERE, "build_api.py"), src, API], check=True)
    shutil.copy(os.path.join(API, "meta.json"), os.path.join(out, "data", "meta.json"))
tot = sum(os.path.getsize(os.path.join(dp, f)) for dp, _, fs in os.walk(out) for f in fs)
print("파일", sum(len(fs) for _, _, fs in os.walk(out)), "개 ·", round(tot / 1e6, 1), "MB")

# 우리 학교 교과서(출판사) 순서 연결표: 단원 이름 · 차시 이름 · 쪽수 · 우리 차시 id 만 (본문 없음)
PUBDIR = os.environ.get("PUBDIR", "/mnt/project-files/차시팩/출판사연결표")
pubs = {}
for b in ("M1", "M2", "M3", "C1", "C2"):
    f = os.path.join(PUBDIR, b + ".json")
    if not os.path.exists(f):
        continue
    for pb in json.load(open(f, encoding="utf-8")).get("publishers", []):
        units = []
        for u in pb.get("units", []):
            for sb in u.get("subs", []) or [{"name": "", "lessons": u.get("lessons", [])}]:
                ls = [{"name": l["name"], "page": l.get("page"), "ours": [x for x in l.get("ours", []) if isinstance(x, str)]} for l in sb.get("lessons", [])]
                if ls:
                    units.append({"name": u["name"] + (" · " + sb["name"] if sb.get("name") else ""), "lessons": ls})
        if units:
            pubs.setdefault(b, []).append({"name": pb["name"], "units": units})
json.dump(pubs, open(os.path.join(out, "data", "pubs.json"), "w", encoding="utf-8"), ensure_ascii=False)
print("출판사 연결표:", {k: [p["name"] for p in v] for k, v in pubs.items()})
# 📱 학생 폰 미리보기 = 웹 게임 엔진 복사본(/play/)
import importlib.util as _iu
_sp = _iu.spec_from_file_location("build_play", os.path.join(os.path.dirname(os.path.abspath(__file__)), "build_play.py"))
_bp = _iu.module_from_spec(_sp); _sp.loader.exec_module(_bp); _bp.main(out)
