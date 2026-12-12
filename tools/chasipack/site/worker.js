// 선생님 공통 비밀번호로 잠근 정적 사이트. 문항(판매용 학습지 원본)이 밖으로 새지 않게 모든 파일을 막고, 맞으면 30일 쿠키.
const COOKIE = 'cp_auth';
const enc = new TextEncoder();
async function token(pw) {
  const key = await crypto.subtle.importKey('raw', enc.encode(pw), {name: 'HMAC', hash: 'SHA-256'}, false, ['sign']);
  const sig = await crypto.subtle.sign('HMAC', key, enc.encode('chasipack-v1'));
  return [...new Uint8Array(sig)].map(b => b.toString(16).padStart(2, '0')).join('');
}
function same(a, b) { if (a.length !== b.length) return false; let d = 0; for (let i = 0; i < a.length; i++) d |= a.charCodeAt(i) ^ b.charCodeAt(i); return d === 0; }
const page = (msg = '') => new Response(`<!DOCTYPE html><html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex, nofollow"><title>차시팩 만들기 · 들어가기</title>
<style>body{margin:0;min-height:100vh;display:grid;place-items:center;background:#123c48;font:16px/1.5 system-ui,sans-serif;color:#1d1b22}
form{background:#fbfaf7;padding:28px;border-radius:16px;width:min(360px,90vw);display:grid;gap:12px}h1{margin:0;font-size:24px}
input{font:inherit;padding:12px;border:1px solid #ccc;border-radius:10px}button{font:inherit;font-weight:800;padding:12px;border:0;border-radius:10px;background:#ff6b2c;color:#fff}
p{margin:0;color:#c0262d;font-size:14px}small{color:#6b6673}</style></head><body><form method="post" action="/__login">
<h1>차시팩 만들기</h1><small>선생님용 · 비밀번호를 넣어 주세요</small><input type="password" name="pw" autocomplete="current-password" required autofocus>
<button>들어가기</button>${msg ? `<p>${msg}</p>` : ''}<small>제작: 모두의 던전 팀</small></form></body></html>`, {status: msg ? 401 : 200, headers: {'content-type': 'text/html;charset=utf-8', 'cache-control': 'no-store', 'x-robots-tag': 'noindex, nofollow'}});

export default {
  async fetch(req, env) {
    const url = new URL(req.url);
    // 검색 차단. TODO(2027-01-29 이후 공개 전환): 이 줄과 noindex 를 빼기.
    if (url.pathname === '/robots.txt') return new Response('User-agent: *\nDisallow: /\n', {headers: {'content-type': 'text/plain', 'x-robots-tag': 'noindex, nofollow'}});
    if (!env.SITE_PASSWORD) return new Response('비밀번호가 아직 설정되지 않았어요', {status: 503, headers: {'x-robots-tag': 'noindex, nofollow'}});
    const good = await token(env.SITE_PASSWORD);
    if (url.pathname === '/__login' && req.method === 'POST') {
      const pw = String((await req.formData()).get('pw') || '');
      if (!same(await token(pw), good)) { await new Promise(r => setTimeout(r, 800)); return page('비밀번호가 달라요'); }
      return new Response(null, {status: 303, headers: {'x-robots-tag': 'noindex, nofollow', location: '/', 'set-cookie': `${COOKIE}=${good}; Path=/; Max-Age=2592000; HttpOnly; Secure; SameSite=Lax`}});
    }
    if (url.pathname === '/__logout') return new Response(null, {status: 303, headers: {'x-robots-tag': 'noindex, nofollow', location: '/', 'set-cookie': `${COOKIE}=; Path=/; Max-Age=0`}});
    const c = (req.headers.get('cookie') || '').split(/;\s*/).find(x => x.startsWith(COOKIE + '='));
    if (!c || !same(c.slice(COOKIE.length + 1), good)) return page();
    let key = decodeURIComponent(url.pathname.slice(1)) || 'index.html';
    if (key.endsWith('/')) key += 'index.html';
    const {value, metadata} = await env.FILES.getWithMetadata(key, {type: 'stream', cacheTtl: 300});
    if (!value) return new Response('없는 파일이에요', {status: 404, headers: {'x-robots-tag': 'noindex, nofollow'}});
    return new Response(value, {headers: {'content-type': metadata?.ct || 'application/octet-stream',
      'cache-control': key === 'index.html' ? 'no-cache' : 'private, max-age=3600', 'x-robots-tag': 'noindex, nofollow'}});
  }
};
