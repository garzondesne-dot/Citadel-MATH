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
const page = (msg = '') => new Response(`<!DOCTYPE html><html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex, nofollow"><title>차시팩 만들기 · 들어가기</title>
<style>body{margin:0;min-height:100vh;display:grid;place-items:center;background:#123c48;font:16px/1.5 system-ui,sans-serif;color:#1d1b22}
form{background:#fbfaf7;padding:28px;border-radius:16px;width:min(360px,90vw);display:grid;gap:12px}h1{margin:0;font-size:24px}
input{font:inherit;padding:12px;border:1px solid #ccc;border-radius:10px}button{font:inherit;font-weight:800;padding:12px;border:0;border-radius:10px;background:#ff6b2c;color:#fff}
p{margin:0;color:#c0262d;font-size:14px}small{color:#6b6673}</style></head><body><form method="post" action="/__login">
<h1>차시팩 만들기</h1><small>선생님용 · 비밀번호를 넣어 주세요</small><input type="password" name="pw" autocomplete="current-password" required autofocus>
<button>들어가기</button>${msg ? `<p>${msg}</p>` : ''}<small>제작: 모두의 던전 팀</small></form></body></html>`, {status: msg ? 401 : 200, headers: {'content-type': 'text/html;charset=utf-8', 'cache-control': 'no-store', 'x-robots-tag': 'noindex, nofollow'}});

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
  return t && same(await sha(key), t.kh) ? t : null;
}
const pub = t => t ? {tid: t.tid, name: t.name, level: t.level, subject: t.subject, status: t.status, admin: !!t.admin, at: t.at, cert: !!t.cert} : null;
// 재직증명서(12-18 선생님): 비공개 ITEMS c/<번호> 에 원본 그대로, 관리자만 열람, 승인 · 거절하면 바로 지움.
const CERT_MAX = 5 * 1024 * 1024, CERT_CT = ['image/jpeg', 'image/png', 'image/webp', 'application/pdf'];
const tcookie = (tid, key) => `${TCOOKIE}=${tid}.${key}; Path=/; Max-Age=31536000; HttpOnly; Secure; SameSite=Lax`;
async function teacherApi(req, url, env, t) {
  if (url.pathname === '/api/me') return json({teacher: pub(t)});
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
      return json({list: all.map(x => ({...pub(x), contact: x.contact, note: x.note, why: x.why || '', certGone: x.certGone || ''})).sort((a, b) => b.at.localeCompare(a.at))});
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
      if (!/^[a-z2-9]{10}$/.test(f.tid || '') || !['approved', 'hold', 'rejected', 'pending'].includes(f.status)) return json({error: '잘못된 요청'}, 400);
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
    const t = await teacherOf(req, env);
    // 들어오기 = 사이트 비밀번호 쿠키 또는 승인된 교사 열쇠
    if (!(c && same(c.slice(COOKIE.length + 1), good)) && !(t && t.status === 'approved')) return page();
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
