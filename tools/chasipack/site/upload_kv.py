"""정식 사이트 올리기 순서:
  1) python web/build_web.py <문항JSON> site/public --api <묶음 폴더>   (화면 파일 · 차시 묶음, 186차시 결과 같음 검사는 web/build_api.py --verify)
  2) site/ 에서 wrangler deploy  3) CF_KV=<ITEMS> CF_ROOT=<묶음 폴더> python upload_kv.py b/  4) CF_KV=<FILES> python upload_kv.py

KV 무료 요금제는 하루 쓰기(put) 1,000건(키 하나 = 1건, 묶어 보내도 키마다 셈). 그래서
  * 올린 값의 sha256 을 기록 파일(CF_MANIFEST, 기본 = 프로젝트 파일 사이트설정/kv-<저장소 앞 8자>.json)에 남기고
    바뀐 키만 올림. --dry-run 은 올릴 개수만 셈. --seed 는 KV 에 이미 있는 값을 읽어(읽기는 하루 10만 건) 기록만 만듦.
  * 한 번에 200건이 넘으면 --force 없이는 멈춤. 실패(429 등)하면 그때까지 성공한 것만 기록.
환경 변수: CF_ACCOUNT · CF_KV · CF_ROOT(기본 public) · CF_TOKEN(프록시가 넣음)"""
import base64, hashlib, json, mimetypes, os, sys, urllib.parse, urllib.request
ACC, NS, TOK = os.environ["CF_ACCOUNT"], os.environ["CF_KV"], os.environ.get("CF_TOKEN", "dummy")
ROOT = os.environ.get("CF_ROOT") or os.path.join(os.path.dirname(os.path.abspath(__file__)), "public")
MAN = os.environ.get("CF_MANIFEST") or f"/mnt/project-files/차시팩/사이트설정/kv-{NS[:8]}.json"
LIMIT = 200
MT = {".js": "text/javascript", ".wasm": "application/wasm", ".json": "application/json", ".html": "text/html; charset=utf-8",
      ".txt": "text/plain; charset=utf-8", ".webp": "image/webp", ".woff2": "font/woff2", ".png": "image/png"}
API = f"https://api.cloudflare.com/client/v4/accounts/{ACC}/storage/kv/namespaces/{NS}"
H = {"Authorization": f"Bearer {TOK}"}
flags = {a for a in sys.argv[1:] if a.startswith("--")}
args = [a for a in sys.argv[1:] if not a.startswith("--")]
_all = sorted(os.path.relpath(os.path.join(d, f), ROOT).replace(os.sep, "/") for d, _, fs in os.walk(ROOT) for f in fs)
# 인자: 파일 경로 또는 「폴더/」(그 아래 전부)
files = [f for a in args for f in ([x for x in _all if x.startswith(a)] if a.endswith("/") else [a])] or _all
sha = lambda b: hashlib.sha256(b).hexdigest()
man = json.load(open(MAN)) if os.path.exists(MAN) else {}

def save():
    os.makedirs(os.path.dirname(MAN), exist_ok=True)
    json.dump(man, open(MAN, "w"), indent=0, sort_keys=True)

if "--seed" in flags:          # 쓰기 없이 기록 만들기
    for k in files:
        try:
            v = urllib.request.urlopen(urllib.request.Request(API + "/values/" + urllib.parse.quote(k, safe=""), headers=H), timeout=120).read()
            man[k] = sha(v)
        except Exception as e:  # noqa: BLE001
            print("없음/못 읽음:", k, e)
    save(); print("기록", len(man), "개 →", MAN); sys.exit()

todo = []
for k in files:
    b = open(os.path.join(ROOT, k), "rb").read()
    if man.get(k) != sha(b):
        todo.append((k, b))
print(f"바뀐 키 {len(todo)} / {len(files)}", [k for k, _ in todo[:10]])
if "--dry-run" in flags or not todo:
    sys.exit()
if len(todo) > LIMIT and "--force" not in flags:
    sys.exit(f"한 번에 {LIMIT}건 넘게 쓰려 함 — 무료 한도(하루 1,000건) 때문에 멈춤. 정말이면 --force")
batch, size = [], 0
def send():
    global batch, size
    if not batch: return
    req = urllib.request.Request(API + "/bulk", data=json.dumps([x for x, _ in batch]).encode(), method="PUT",
                                 headers={**H, "Content-Type": "application/json"})
    try:
        r = json.load(urllib.request.urlopen(req, timeout=600))
    except urllib.error.HTTPError as e:
        save(); sys.exit(f"올리기 실패 {e.code}: {e.read()[:300]!r} — 앞서 성공한 것만 기록함")
    if not r.get("success"):
        save(); sys.exit(f"올리기 실패: {r.get('errors')}")
    for x, h in batch:
        man[x["key"]] = h
    save(); print("올림", len(batch), "개"); batch, size = [], 0
for k, b in todo:
    ext = os.path.splitext(k)[1]
    batch.append(({"key": k, "value": base64.b64encode(b).decode(), "base64": True,
                   "metadata": {"ct": MT.get(ext) or mimetypes.guess_type(k)[0] or "application/octet-stream"}}, sha(b)))
    size += len(b)
    if size > 12_000_000: send()
send()
