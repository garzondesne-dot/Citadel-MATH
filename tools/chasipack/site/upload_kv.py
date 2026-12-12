"""public/ 의 파일을 Cloudflare KV(chasipack-files)에 올림. wrangler 의 정적 파일 올리기가 막힌 환경용.
쓰기: python upload_kv.py [바뀐 파일만: 경로 …]  (환경 변수 CF_ACCOUNT · CF_KV · CF_TOKEN)"""
import base64, json, mimetypes, os, sys, urllib.request
ACC, NS, TOK = os.environ["CF_ACCOUNT"], os.environ["CF_KV"], os.environ.get("CF_TOKEN", "dummy")
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "public")
MT = {".js": "text/javascript", ".wasm": "application/wasm", ".json": "application/json", ".html": "text/html; charset=utf-8",
      ".txt": "text/plain; charset=utf-8", ".webp": "image/webp", ".woff2": "font/woff2", ".png": "image/png"}
files = sys.argv[1:] or [os.path.relpath(os.path.join(d, f), ROOT) for d, _, fs in os.walk(ROOT) for f in fs]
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
