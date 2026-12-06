// 🏰 공통수학1 성채 7층 검사 (📚 차시팩 #1 · 2026-12-06): node castle/evalcm1.test.js  (HERO = 정식 코드가 있는 저장소 · 기본 /home/user/Citadel-MATH)
// ① 정식 엔진(ui · lessons.js)에 그대로 등록됨 ② 층 · 방 · 👑 하나 · 해금 차시 = 중단원 범위 ③ 첫 시도 = 판 0 · 재도전 200 번 = 판 1 ~ 6 안 · 판 0 안 나옴
// ④ 문항 꼴(보기 겹침 · 정답 번호 범위 · 정답 하나 · ox 참거짓 · number 정수) ⑤ 정답 다시 계산 = 수 하나로 끝나는 꼴은 문항 글에서 다시 셈(아래 RE 표)
const fs = require('fs'), path = require('path'), vm = require('vm');
const HERO = process.env.HERO || '/home/user/Citadel-MATH';
const ctx = vm.createContext({ console }); ctx.window = ctx;
for (const f of ['js/engine/ui.js', 'js/engine/lessons.js']) vm.runInContext(fs.readFileSync(path.join(HERO, f), 'utf8'), ctx, { filename: f });
const UNITS = [['u1', 1, 4], ['u2', 5, 9], ['u3', 10, 15], ['u4', 16, 19], ['u5', 20, 26], ['u6', 27, 32], ['u7', 33, 36]];
for (const [u] of UNITS) vm.runInContext(fs.readFileSync(path.join(__dirname, `eval-cm1-${u}.js`), 'utf8'), ctx, { filename: u });
const DS = ctx.DS; let fail = 0, count = 0;
const check = (c, m) => { count++; if (!c) { fail++; if (fail < 40) console.error('FAIL:', m); } };
const sig = (qs) => qs.map((q) => q.question + '|' + (q.choices || q.options || []).join('/')).join('#');
const ncomb = (n, r) => { let x = 1; for (let i = 0; i < r; i++) x = (x * (n - i)) / (i + 1); return x; };
const nperm = (n, r) => { let x = 1; for (let i = 0; i < r; i++) x *= n - i; return x; };
const SUBD = { '₀': 0, '₁': 1, '₂': 2, '₃': 3, '₄': 4, '₅': 5, '₆': 6, '₇': 7, '₈': 8, '₉': 9 };
const sn = (s) => Number([...s].map((c) => SUBD[c]).join(''));
// 수 하나로 끝나는 문항: 문항 글만 읽고 다시 계산 (틀 코드를 쓰지 않음)
const RE = [
  [/^([₀-₉]+)P([₀-₉]+) 의 값은\?$/, (m) => nperm(sn(m[1]), sn(m[2]))],
  [/^([₀-₉]+)C([₀-₉]+) 의 값은\?$/, (m) => ncomb(sn(m[1]), sn(m[2]))],
];
let recomputed = 0;
UNITS.forEach(([u, lo, hi], k) => {
  const L = DS.Lessons.get(`eval-cm1-${u}`);
  check(L && L.eval && L.floor === k + 1 && L.rooms.length >= 8, `${u}: 등록 · ${k + 1}층 · 방 8개 이상`);
  check(L.rooms.filter((r) => r.boss).length === 1, `${u}: 👑 하나`);
  check(L.rooms.every((r) => r.no >= lo && r.no <= hi), `${u}: 해금 차시 ${lo} ~ ${hi}`);
  for (const r of L.rooms) {
    const m = L.monsters[r.id], q0 = L.items(r.id, 'x', 0);
    check(sig(q0) === sig(JSON.parse(JSON.stringify(m.make(0, null)))), `${u} ${r.id}: 첫 시도 = 판 0`);
    const seen = new Set();
    for (let a = 1; a <= 200; a++) { const qs = L.items(r.id, `s${a % 17}`, a); seen.add(sig(qs)); check(sig(qs) !== sig(q0), `${u} ${r.id}: 재도전에 판 0`); if (a <= 3 || a % 50 === 0) qs.forEach((q, i) => form(q, `${u} ${r.id} 재도전 ${a} (${i + 1})`)); }
    check(seen.size >= 3, `${u} ${r.id}: 재도전 판 ${seen.size}개(3 이상)`);
    q0.forEach((q, i) => { form(q, `${u} ${r.id} (${i + 1})`); const hit = RE.find(([re, f]) => f && re.test(q.question)); if (hit) { recomputed++; check(q.answer === hit[1](q.question.match(hit[0])), `${u} ${r.id}: 다시 계산 ${q.answer}`); } });
  }
});
function form(q, tag) {
  if (q.type === 'choice') { check(new Set(q.choices).size === q.choices.length && q.answerIndex >= 0 && q.answerIndex < q.choices.length && q.answer === q.choices[q.answerIndex], `${tag}: 선다 꼴`); }
  else if (q.type === 'multi') check(new Set(q.options).size === q.options.length && q.answer.length >= 1 && q.answer.length < q.options.length && q.answer.every((i) => i >= 0 && i < q.options.length), `${tag}: 여러 개 꼴`);
  else if (q.type === 'ox') check(typeof q.answer === 'boolean', `${tag}: OX 꼴`);
  else if (q.type === 'number') check(Number.isInteger(q.answer) && Math.abs(q.answer) <= 9999, `${tag}: 숫자 꼴`);
  else check(false, `${tag}: 꼴 ${q.type}`);
  check(q.solution && q.solution.length <= 90 && !/위의 |앞에서 |그림에서|표에서/.test(q.question), `${tag}: 풀이 · 혼자 풀림 낱말`);
}
console.log(`${fail ? '❌' : '✅'} 공통수학1 성채 7층 · 검사 ${count} · 실패 ${fail} · 글에서 다시 계산 ${recomputed}`);
process.exit(fail ? 1 : 0);
