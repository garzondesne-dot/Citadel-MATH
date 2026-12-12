"""정식 사이트 올리기 순서:
  1) python web/build_web.py <문항JSON> site/public --api <묶음 폴더>   (화면 파일 · 차시 묶음, 186차시 결과 같음 검사는 web/build_api.py --verify)
  2) site/ 에서 wrangler deploy  3) CF_KV=<ITEMS> CF_ROOT=<묶음 폴더> python upload_kv.py b/  4) CF_KV=<FILES> python upload_kv.py

public/ 의 파일을 Cloudflare KV(chasipack-files)에 올림. wrangler 의 정적 파일 올리기가 막힌 환경용.
쓰기: python upload_kv.py [바뀐 파일만: 경로 …]  (환경 변수 CF_ACCOUNT · CF_KV · CF_TOKEN)"""
import base64, json, mimetypes, os, sys, urllib.request
ACC, NS, TOK = os.environ["CF_ACCOUNT"], os.environ["CF_KV"], os.environ.get("CF_TOKEN", "dummy")
ROOT = os.environ.get("CF_ROOT") or os.path.join(os.path.dirname(os.path.abspath(__file__)), "public")
# 비공개 문항 묶음: CF_KV=<ITEMS id> CF_ROOT=<build_web --api 폴더> python upload_kv.py b/  (meta.json 은 화면 쪽 data/ 에 이미 있음)
MT = {".js": "text/javascript", ".wasm": "application/wasm", ".json": "application/json", ".html": "text/html; charset=utf-8",
      ".txt": "text/plain; charset=utf-8", ".webp": "image/webp", ".woff2": "font/woff2", ".png": "image/png"}
_all = [os.path.relpath(os.path.join(d, f), ROOT) for d, _, fs in os.walk(ROOT) for f in fs]
# 인자: 파일 경로 또는 「폴더/」(그 아래 전부)
files = [f for a in sys.argv[1:] for f in ([x for x in _all if x.replace(os.sep, "/").startswith(a)] if a.endswith("/") else [a])] or _all
batch, size = [], 0
def send():
    global batch, size
    if not batch: return
    req = urllib.request.Request(f"https://api.cloudflare.com/client/v4/accounts/{ACC}/storage/kv/namespaces/{NS}/bulk",
                                 data=json.dumps(batch).encode(), method="PUT",
                                 headers={"Authorization": f"Bearer {TOK}", "Content-Type": "application/json"})
    r = json.load(urllib.request.urlopen(req, timeout=600))
    print("올림", len(batch), "개", r.get("success"), r.get("errors")); batch, size = [], 0
for rel in sorted(files):
    rel = rel.replace(os.sep, "/")
    b = open(os.path.join(ROOT, rel), "rb").read()
    ext = os.path.splitext(rel)[1]
    batch.append({"key": rel, "value": base64.b64encode(b).decode(), "base64": True,
                  "metadata": {"ct": MT.get(ext) or mimetypes.guess_type(rel)[0] or "application/octet-stream"}})
    size += len(b)
    if size > 12_000_000: send()
send()
