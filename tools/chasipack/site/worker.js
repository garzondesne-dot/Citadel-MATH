// 선생님 공통 비밀번호로 잠근 정적 사이트. 문항(판매용 학습지 원본)이 밖으로 새지 않게 모든 파일을 막고, 맞으면 30일 쿠키.
// 문항은 화면 파일(FILES)에 없음: 고른 차시의 묶음만 /api/rooms 가 비공개 저장소(ITEMS)에서 꺼내 줌.
const COOKIE = 'cp_auth';
const enc = new TextEncoder();
async function token(pw) {
  const key = await crypto.subtle.importKey('raw', enc.encode(pw), {name: 'HMAC', hash: 'SHA-256'}, false, ['sign']);
  const sig = await crypto.subtle.sign('HMAC', key, enc.encode('chasipack-v1'));
  return [...new Uint8Array(sig)].map(b => b.toString(16).padStart(2, '0')).join('');
}
function same(a, b) { if (a.length !== b.length) return false; let d = 0; for (let i = 0; i < a.length; i++) d |= a.charCodeAt(i) ^ b.charCodeAt(i); return d === 0; }
let GBTN = '';   // 구글 로그인 단추(GOOGLE_CLIENT_ID 가 있을 때만, 요청마다 같은 값)
const page = (msg = '') => new Response(`<!DOCTYPE html><html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex, nofollow"><title>차시팩 만들기 · 들어가기</title>
<style>body{margin:0;min-height:100vh;display:grid;place-items:center;background:#123c48;font:16px/1.5 system-ui,sans-serif;color:#1d1b22}
form{background:#fbfaf7;padding:28px;border-radius:16px;width:min(360px,90vw);display:grid;gap:12px}h1{margin:0;font-size:24px}
input{font:inherit;padding:12px;border:1px solid #ccc;border-radius:10px}button{font:inherit;font-weight:800;padding:12px;border:0;border-radius:10px;background:#ff6b2c;color:#fff}
p{margin:0;color:#c0262d;font-size:14px}small{color:#6b6673}</style></head><body><form method="post" action="/__login">
<h1>차시팩 만들기</h1><small>선생님용 · 비밀번호를 넣어 주세요</small><input type="password" name="pw" autocomplete="current-password" required autofocus>
<button>들어가기</button>${msg ? `<p>${msg}</p>` : ''}${GBTN}<small>제작: 모두의 던전 팀</small></form></body></html>`, {status: msg ? 401 : 200, headers: {'content-type': 'text/html;charset=utf-8', 'cache-control': 'no-store', 'x-robots-tag': 'noindex, nofollow'}});

const ROOM = /^[A-Z]\d-\d+-(?:\d{2}|[A-Z])$/;   // 차시(02) · 성채(C, 12-15 성채 수업)
const MAXROOMS = 8;   // 한 번에 고를 수 있는 차시 수(한 단원 통째로 내려받기 막기)
const json = (o, status = 200) => new Response(JSON.stringify(o), {status, headers: {'content-type': 'application/json;charset=utf-8',
  'cache-control': 'private, no-store', 'x-robots-tag': 'noindex, nofollow', 'x-content-type-options': 'nosniff'}});
// 고른 차시 묶음을 합쳐 줌: 같은 방은 한 번, 성채(단원평가)는 파도 후보 문항을 합침
async function rooms(url, env) {
  const ids = [...new Set((url.searchParams.get('ids') || '').split(',').filter(Boolean))];
  if (!ids.length || ids.length > MAXROOMS || !ids.every(i => ROOM.test(i))) return json({error: `차시는 1~${MAXROOMS}개, 예: M1-1-02`}, 400);
  const got = await Promise.all(ids.map(i => env.ITEMS.get('b/' + i + '.json', {type: 'json', cacheTtl: 300})));
  const miss = ids.filter((_, k) => !got[k]);
  if (miss.length) return json({error: '없는 차시: ' + miss.join(', ')}, 404);
  const by = new Map(), idx = [];
  for (const b of got) {
    idx.push(...b.idx);
    for (const r of b.rooms) {
      const have = by.get(r.room);
      if (!have) { by.set(r.room, r); continue; }
      if (!/-\d{2}$/.test(r.room)) { const s = new Set(have.problems.map(p => p.id)); have.problems.push(...r.problems.filter(p => !s.has(p.id))); }
    }
  }
  return json({rooms: [...by.values()], idx});
}

// ── 교사 가입(12-18 선생님 결정: 관리자 승인만) ──
// 사이트 비밀번호 안쪽에서만 신청할 수 있음(공개 가입 안내 없음). 승인된 교사는 개인 열쇠 쿠키로도 들어옴.
// 저장 = 비공개 ITEMS 의 t/<번호>.json (열쇠는 SHA-256 만 둠). 관리자 = admin:true 인 교사(선생님 본인)만.
const TCOOKIE = 'cp_t';
const hex = b => [...new Uint8Array(b)].map(x => x.toString(16).padStart(2, '0')).join('');
const sha = async t => hex(await crypto.subtle.digest('SHA-256', enc.encode(t)));
const rand = n => { const a = new Uint8Array(n); crypto.getRandomValues(a); return [...a].map(x => 'abcdefghijkmnpqrstuvwxyz23456789'[x % 32]).join(''); };
const clip = (v, n) => String(v || '').replace(/[\u0000-\u001f<>]/g, '').trim().slice(0, n);
async function teacherOf(req, env) {
  const c = (req.headers.get('cookie') || '').split(/;\s*/).find(x => x.startsWith(TCOOKIE + '='));
  if (!c) return null;
  const [tid, key] = c.slice(TCOOKIE.length + 1).split('.');
  if (!/^[a-z2-9]{10}$/.test(tid || '') || !key) return null;
  const t = await env.ITEMS.get('t/' + tid + '.json', {type: 'json'});
  if (!t) return null;
  const h = await sha(key);
  return same(h, t.kh) || (t.ks || []).some(x => same(h, x)) ? t : null;
}
const pub = t => t ? {tid: t.tid, name: t.name, level: t.level, subject: t.subject, status: t.status, admin: !!t.admin, at: t.at, cert: !!t.cert, g: !!t.gsub} : null;
// 재직증명서(12-18 선생님): 비공개 ITEMS c/<번호> 에 원본 그대로, 관리자만 열람, 승인 · 거절하면 바로 지움.
const CERT_MAX = 5 * 1024 * 1024, CERT_CT = ['image/jpeg', 'image/png', 'image/webp', 'application/pdf'];
const tcookie = (tid, key) => `${TCOOKIE}=${tid}.${key}; Path=/; Max-Age=31536000; HttpOnly; Secure; SameSite=Lax`;
// ── 구글 로그인(12-18 선생님: 구글 = 준회원, 재직증명서 승인 = 정회원) ──
// Google Identity Services 리디렉션 방식: 구글이 /auth/google 로 ID 토큰(credential)을 POST → 구글 공개키로 서명 검사.
// 이메일은 t/<번호>.json 에만(관리자 목록에서만 보임), 화면 · 저장소에는 안 남김. 처음 가입은 사이트 비밀번호 안쪽에서만.
const dec = new TextDecoder();
const b64u = x => Uint8Array.from(atob(x.replace(/-/g, '+').replace(/_/g, '/').padEnd(Math.ceil(x.length / 4) * 4, '=')), c => c.charCodeAt(0));
let JWKS = null, JWKS_AT = 0;
async function gKeys(env) {
  if (env.G_JWKS_TEST) return JSON.parse(env.G_JWKS_TEST).keys;   // 로컬 시험 전용(.dev.vars) — 실제 사이트엔 없음
  if (JWKS && Date.now() - JWKS_AT < 3600e3) return JWKS;
  const r = await fetch('https://www.googleapis.com/oauth2/v3/certs');
  if (!r.ok) throw new Error('google keys ' + r.status);
  JWKS = (await r.json()).keys; JWKS_AT = Date.now(); return JWKS;
}
async function gVerify(tok, env) {
  const [h, p, sg] = String(tok || '').split('.');
  if (!h || !p || !sg) return null;
  let hd, pl; try { hd = JSON.parse(dec.decode(b64u(h))); pl = JSON.parse(dec.decode(b64u(p))); } catch (e) { return null; }
  if (hd.alg !== 'RS256') return null;
  const jwk = (await gKeys(env)).find(k => k.kid === hd.kid);
  if (!jwk) return null;
  const key = await crypto.subtle.importKey('jwk', jwk, {name: 'RSASSA-PKCS1-v1_5', hash: 'SHA-256'}, false, ['verify']);
  if (!(await crypto.subtle.verify('RSASSA-PKCS1-v1_5', key, b64u(sg), enc.encode(h + '.' + p)))) return null;
  const now = Date.now() / 1000;
  if (!['accounts.google.com', 'https://accounts.google.com'].includes(pl.iss) || pl.aud !== env.GOOGLE_CLIENT_ID || !(pl.exp > now) || !pl.sub || pl.email_verified !== true) return null;
  return pl;
}
const cookieOf = (req, n) => { const c = (req.headers.get('cookie') || '').split(/;\s*/).find(x => x.startsWith(n + '=')); return c ? decodeURIComponent(c.slice(n.length + 1)) : ''; };
async function googleIn(req, url, env, pwOk) {
  if (!env.GOOGLE_CLIENT_ID) return page('구글 로그인이 아직 켜지지 않았어요');
  const f = await req.formData().catch(() => null);
  const cred = f && f.get('credential'), csrf = f && f.get('g_csrf_token');
  // 구글은 다른 사이트에서 POST 로 돌려보냄 → SameSite=Lax 쿠키(cp_auth · cp_t)가 안 따라옴. 한 번 같은 사이트에서 다시 보내 쿠키를 싣는다(2026-12-19).
  if (f && !f.get('b') && !cookieOf(req, COOKIE) && !cookieOf(req, TCOOKIE) && /^[\w-]+\.[\w-]+\.[\w-]+$/.test(String(cred || '')) && /^[\w-]{1,200}$/.test(String(csrf || ''))) {
    return new Response(`<!DOCTYPE html><html lang="ko"><head><meta charset="utf-8"><meta name="robots" content="noindex, nofollow"><title>들어가는 중</title></head><body style="background:#123;color:#fff;font:16px system-ui;display:grid;place-items:center;min-height:90vh"><form method="post" action="/auth/google"><input type="hidden" name="credential" value="${cred}"><input type="hidden" name="g_csrf_token" value="${csrf}"><input type="hidden" name="b" value="1"><noscript><button>계속</button></noscript></form><p>들어가는 중…</p><script>document.forms[0].submit()</script></body></html>`, { headers: { 'content-type': 'text/html;charset=utf-8', 'cache-control': 'no-store', 'x-robots-tag': 'noindex, nofollow', 'referrer-policy': 'no-referrer' } });
  }
  if (!cred || !csrf || !same(String(csrf), cookieOf(req, 'g_csrf_token'))) return page('구글 로그인을 다시 해 주세요');
  const pl = await gVerify(cred, env).catch(() => null);
  if (!pl) { await new Promise(r => setTimeout(r, 800)); return page('구글 계정을 확인하지 못했어요'); }
  const go = (tid, key, to = '/') => new Response(null, {status: 303, headers: {'x-robots-tag': 'noindex, nofollow', location: to, 'set-cookie': tcookie(tid, key)}});
  const email = clip(pl.email, 120).toLowerCase();
  const linked = await env.ITEMS.get('g/' + pl.sub);
  if (linked) {
    const t = await env.ITEMS.get('t/' + linked + '.json', {type: 'json'});
    if (!t || t.status === 'rejected') return page('이 계정은 쓸 수 없어요');
    const key = rand(32); t.ks = [...(t.ks || []), await sha(key)].slice(-8); t.email = email;
    await env.ITEMS.put('t/' + t.tid + '.json', JSON.stringify(t));
    return go(t.tid, key);
  }
  const t0 = await teacherOf(req, env);
  if (t0 && !t0.gsub) {   // 이미 가입한 선생님이 구글 계정을 이어 붙임
    t0.gsub = pl.sub; t0.email = email;
    const key = rand(32); t0.ks = [...(t0.ks || []), await sha(key)].slice(-8);
    await env.ITEMS.put('t/' + t0.tid + '.json', JSON.stringify(t0));
    await env.ITEMS.put('g/' + pl.sub, t0.tid);
    return go(t0.tid, key, '/?me=1');
  }
  if (!pwOk) return page('처음 가입은 비밀번호로 들어온 뒤 「👤 내 공간」에서 해 주세요');
  const tid = rand(10), key = rand(32);
  const rec = {tid, name: clip(pl.name, 30), level: '', subject: '수학', contact: '', note: '', status: 'member', at: new Date().toISOString(),
    kh: await sha(rand(32)), ks: [await sha(key)], gsub: pl.sub, email};
  await env.ITEMS.put('t/' + tid + '.json', JSON.stringify(rec));
  await env.ITEMS.put('g/' + pl.sub, tid);
  return go(tid, key, '/?me=1');
}
async function teacherApi(req, url, env, t) {
  if (url.pathname === '/api/me') return json({teacher: pub(t), google: env.GOOGLE_CLIENT_ID || ''});
  if (url.pathname === '/api/apply' && req.method === 'POST') {   // 준회원 → 정회원 신청(재직증명서는 /api/cert 로 따로)
    if (!t) return json({error: '먼저 구글 계정으로 가입해 주세요'}, 401);
    if (t.status === 'approved' || t.status === 'rejected') return json({error: '이미 확인이 끝났어요'}, 400);
    const f = await req.json().catch(() => ({}));
    const name = clip(f.name, 30), level = clip(f.level, 10);
    if (!name || !level || !f.agree) return json({error: '이름 · 학교급 · 확인 체크가 필요해요'}, 400);
    Object.assign(t, {name, level, subject: clip(f.subject, 30), contact: clip(f.contact, 80), note: clip(f.note, 200)});
    if (t.status === 'member') { t.status = 'pending'; t.applied = new Date().toISOString(); }
    await env.ITEMS.put('t/' + t.tid + '.json', JSON.stringify(t));
    return json({ok: true, teacher: pub(t)});
  }
  if (url.pathname === '/api/join' && req.method === 'POST') {
    if (t) return json({teacher: pub(t)});
    const f = await req.json().catch(() => ({}));
    const name = clip(f.name, 30), level = clip(f.level, 10), subject = clip(f.subject, 30), contact = clip(f.contact, 80), note = clip(f.note, 200);
    if (!name || !level || !f.agree) return json({error: '이름 · 학교급 · 확인 체크가 필요해요'}, 400);
    const tid = rand(10), key = rand(32);
    const rec = {tid, name, level, subject, contact, note, status: 'pending', at: new Date().toISOString(), kh: await sha(key)};
    await env.ITEMS.put('t/' + tid + '.json', JSON.stringify(rec));
    return new Response(JSON.stringify({teacher: pub(rec)}), {headers: {'content-type': 'application/json;charset=utf-8', 'cache-control': 'no-store',
      'x-robots-tag': 'noindex, nofollow', 'set-cookie': tcookie(tid, key)}});
  }
  if (url.pathname === '/api/key' && req.method === 'POST') {   // 다른 기기용 새 열쇠(승인된 교사만) — 예전 열쇠는 그때 못 씀
    if (!t || t.status !== 'approved') return json({error: '승인된 선생님만'}, 403);
    const key = rand(32); t.kh = await sha(key);
    await env.ITEMS.put('t/' + t.tid + '.json', JSON.stringify(t));
    return new Response(JSON.stringify({link: `${url.origin}/__key?k=${t.tid}.${key}`}), {headers: {'content-type': 'application/json;charset=utf-8',
      'cache-control': 'no-store', 'x-robots-tag': 'noindex, nofollow', 'set-cookie': tcookie(t.tid, key)}});
  }
  if (url.pathname === '/api/cert' && req.method === 'POST') {   // 신청한 교사가 재직증명서 올리기(승인 전만)
    if (!t) return json({error: '먼저 가입 신청을 해 주세요'}, 401);
    if (t.status === 'approved' || t.status === 'rejected') return json({error: '이미 확인이 끝났어요'}, 400);
    const ct = (req.headers.get('content-type') || '').split(';')[0].trim().toLowerCase(), n = +(req.headers.get('content-length') || 0);
    if (!CERT_CT.includes(ct)) return json({error: '사진(JPG · PNG · WEBP)이나 PDF 만 올릴 수 있어요'}, 415);
    if (!n || n > CERT_MAX) return json({error: '5MB 이하 파일만 올릴 수 있어요'}, 413);
    const buf = await req.arrayBuffer();
    if (buf.byteLength !== n || buf.byteLength > CERT_MAX) return json({error: '파일을 다 받지 못했어요'}, 400);
    await env.ITEMS.put('c/' + t.tid, buf, {metadata: {ct}});
    t.cert = {ct, size: n, at: new Date().toISOString()};
    await env.ITEMS.put('t/' + t.tid + '.json', JSON.stringify(t));
    return json({ok: true, teacher: pub(t)});
  }
  if (url.pathname.startsWith('/api/admin/')) {
    if (!t || !t.admin || t.status !== 'approved') return json({error: '관리자만'}, 403);
    if (url.pathname === '/api/admin/list') {
      const l = await env.ITEMS.list({prefix: 't/'});
      const all = (await Promise.all(l.keys.map(k => env.ITEMS.get(k.name, {type: 'json'})))).filter(Boolean);
      return json({list: all.map(x => ({...pub(x), contact: x.contact, note: x.note, email: x.email || '', why: x.why || '', certGone: x.certGone || ''})).sort((a, b) => b.at.localeCompare(a.at))});
    }
    if (url.pathname === '/api/admin/cert') {
      const tid = url.searchParams.get('tid') || '';
      if (!/^[a-z2-9]{10}$/.test(tid)) return json({error: '잘못된 요청'}, 400);
      const {value, metadata} = await env.ITEMS.getWithMetadata('c/' + tid, {type: 'stream'});
      if (!value) return json({error: '파일이 없어요(확인이 끝나 지웠거나 올리지 않음)'}, 404);
      return new Response(value, {headers: {'content-type': CERT_CT.includes(metadata?.ct) ? metadata.ct : 'application/octet-stream',
        'content-disposition': 'inline', 'cache-control': 'no-store, private', 'x-content-type-options': 'nosniff',
        'content-security-policy': "sandbox; default-src 'none'; img-src 'self' data: blob:; style-src 'unsafe-inline'; object-src 'self'",
        'referrer-policy': 'no-referrer', 'x-robots-tag': 'noindex, nofollow'}});
    }
    if (url.pathname === '/api/admin/decide' && req.method === 'POST') {
      const f = await req.json().catch(() => ({}));
      if (!/^[a-z2-9]{10}$/.test(f.tid || '') || !['approved', 'hold', 'rejected', 'pending', 'member'].includes(f.status)) return json({error: '잘못된 요청'}, 400);
      if (f.tid === t.tid) return json({error: '내 계정은 바꿀 수 없어요'}, 400);
      const x = await env.ITEMS.get('t/' + f.tid + '.json', {type: 'json'});
      if (!x) return json({error: '없는 신청'}, 404);
      x.status = f.status; x.why = clip(f.why, 120); x.decided = new Date().toISOString();
      if (f.status === 'approved' || f.status === 'rejected') { await env.ITEMS.delete('c/' + f.tid); if (x.cert) x.certGone = x.decided; delete x.cert; }
      await env.ITEMS.put('t/' + f.tid + '.json', JSON.stringify(x));
      return json({ok: true, teacher: pub(x)});
    }
  }
  return null;
}

export default {
  async fetch(req, env) {
    const url = new URL(req.url);
    // 검색 차단. TODO(2027-01-29 이후 공개 전환): 이 줄과 noindex 를 빼기.
    if (url.pathname === '/robots.txt') return new Response('User-agent: *\nDisallow: /\n', {headers: {'content-type': 'text/plain', 'x-robots-tag': 'noindex, nofollow'}});
    if (!env.SITE_PASSWORD) return new Response('비밀번호가 아직 설정되지 않았어요', {status: 503, headers: {'x-robots-tag': 'noindex, nofollow'}});
    const good = await token(env.SITE_PASSWORD);
    const cid = String(env.GOOGLE_CLIENT_ID || '').replace(/[^\w.-]/g, '');
    GBTN = cid ? `<small>또는</small><div id="gbtn" style="min-height:44px"></div><script>function gdraw(){google.accounts.id.initialize({client_id:${JSON.stringify(cid)},ux_mode:'redirect',login_uri:location.origin+'/auth/google'});google.accounts.id.renderButton(document.getElementById('gbtn'),{type:'standard',text:'signin_with',locale:'ko',width:300});}</script><script src="https://accounts.google.com/gsi/client" async onload="gdraw()"></script><small>구글 로그인은 가입한 선생님만 · 처음이면 비밀번호로 들어와 가입해요</small>` : '';
    if (url.pathname === '/__login' && req.method === 'POST') {
      const pw = String((await req.formData()).get('pw') || '');
      if (!same(await token(pw), good)) { await new Promise(r => setTimeout(r, 800)); return page('비밀번호가 달라요'); }
      return new Response(null, {status: 303, headers: {'x-robots-tag': 'noindex, nofollow', location: '/', 'set-cookie': `${COOKIE}=${good}; Path=/; Max-Age=2592000; HttpOnly; Secure; SameSite=Lax`}});
    }
    if (url.pathname === '/__logout') { const h = new Headers({'x-robots-tag': 'noindex, nofollow', location: '/'}); h.append('set-cookie', `${COOKIE}=; Path=/; Max-Age=0`); h.append('set-cookie', `${TCOOKIE}=; Path=/; Max-Age=0`); return new Response(null, {status: 303, headers: h}); }
    if (url.pathname === '/__key') {   // 승인된 교사의 개인 열쇠 링크(다른 기기) → 쿠키 놓고 처음 화면으로
      const [tid, key] = (url.searchParams.get('k') || '').split('.');
      const t = /^[a-z2-9]{10}$/.test(tid || '') && key ? await env.ITEMS.get('t/' + tid + '.json', {type: 'json'}) : null;
      if (!t || t.status !== 'approved' || !same(await sha(key), t.kh)) { await new Promise(r => setTimeout(r, 800)); return page('열쇠가 맞지 않아요'); }
      return new Response(null, {status: 303, headers: {'x-robots-tag': 'noindex, nofollow', location: '/', 'set-cookie': tcookie(tid, key)}});
    }
    const c = (req.headers.get('cookie') || '').split(/;\s*/).find(x => x.startsWith(COOKIE + '='));
    const pwOk = !!(c && same(c.slice(COOKIE.length + 1), good));
    if (url.pathname === '/auth/google' && req.method === 'POST') return googleIn(req, url, env, pwOk);
    const t = await teacherOf(req, env);
    // 들어오기 = 사이트 비밀번호 · 승인된 교사 · 구글로 가입한 준회원(거절 제외). 첫 가입은 비밀번호 안쪽에서만이라 모르는 사람은 못 들어옴.
    if (!pwOk && !(t && (t.status === 'approved' || (t.gsub && t.status !== 'rejected')))) return page();
    const tr = url.pathname.startsWith('/api/') && await teacherApi(req, url, env, t);
    if (tr) return tr;
    if (url.pathname === '/api/rooms') return rooms(url, env);
    let key = decodeURIComponent(url.pathname.slice(1)) || 'index.html';
    if (key.endsWith('/')) key += 'index.html';
    const {value, metadata} = await env.FILES.getWithMetadata(key, {type: 'stream', cacheTtl: 300});
    if (!value) return new Response('없는 파일이에요', {status: 404, headers: {'x-robots-tag': 'noindex, nofollow'}});
    return new Response(value, {headers: {'content-type': metadata?.ct || 'application/octet-stream',
      'cache-control': key === 'index.html' ? 'no-cache' : 'private, max-age=3600', 'x-robots-tag': 'noindex, nofollow'}});
  }
};
