"""공통수학1 성채 7층 → 정식 성채 파일 꼴(lessons/eval-N.js 와 같은 등록 꼴) (📚 차시팩 #1 · 2026-12-06)
   방 하나 = 문제 하나 · 첫 시도 = 판 0 · 재도전 = 판 1 ~ 6 중 하나(시드) · 수업 팩과 다른 씨앗(20261123)으로 뽑아 숫자가 겹치지 않음
   1관 기본 = 형성평가 1 · 2번 꼴 · 2관 익히기 = 형성평가 3 · 4번 꼴 · 3관 산 = 차시의 산(소레이드 단계 그대로) · 4관 도전 = 수업에서 여유로 내린 무거운 내용(21 ω · 30 이웃 · 32 적어도 · 선생님 12/6)
   👑 = 그 층 마지막 산 방 · 방 no = 그 문제가 나온 차시(그 차시 진도를 나가면 열림)
   쓰는 법: cd docs/handoff/cm1 && python3 castle/gen_castle.py  → castle/eval-cm1-u1.js … u7.js · castle/castle-cm1.md
   게임에는 넣지 않음(내년용) — 넣을 때 손발이 lessons/ 로 옮기고 index · sw CORE 에 더함"""
import sys, os, json, importlib, re
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
sys.path[:0] = [ROOT, os.path.join(ROOT, 'lessons')]
from cm1lib import build
UNITS = [('u1', 'Ⅰ-1 다항식의 연산', range(1, 5)), ('u2', 'Ⅰ-2 나머지정리와 인수분해', range(5, 10)), ('u3', 'Ⅱ-1 복소수와 이차방정식', range(10, 16)),
         ('u4', 'Ⅱ-2 이차방정식과 이차함수', range(16, 20)), ('u5', 'Ⅱ-3 여러 가지 방정식과 부등식', range(20, 27)), ('u6', 'Ⅲ-1 경우의 수', range(27, 33)), ('u7', 'Ⅳ-1 행렬과 그 연산', range(33, 37))]
TOP = {21: ('ω',), 30: ('이웃',), 32: ('적어도',)}   # 4관 도전으로 올릴 여유 문제(제목 낱말)
SPR = ['castle1:0', 'castle1:1', 'castle2:0', 'castle2:1', 'castle3:0', 'castle3:1', 'castle3:2', 'castle3:3', 'castle3:4']


def eng(it):
    """팩 꼴 문항 → 엔진 꼴(정식 eval 과 같은 칸)"""
    o = dict(type=it['type'], question=it['q'], solution=it['sol'])
    if it['type'] == 'choice': o.update(choices=it['ch'], answerIndex=int(it['a']), answer=it['ch'][int(it['a'])])
    elif it['type'] == 'multi': o.update(options=it['ch'], answer=[int(x) for x in it['a'].split(',')])
    elif it['type'] == 'ox': o.update(answer=it['a'] == 'O')
    elif it['type'] == 'number': o.update(answer=int(it['a']))
    else: raise SystemExit(f"꼴 {it['type']}")
    return o


md = ['# 공통수학1 성채 7층 (eval 꼴) — 방 목록', '', '> 방 하나 = 문제 하나 · 첫 시도 = 판 0 · 재도전 = 판 1 ~ 6 · 👑 = 층의 마지막 산 · 4관 도전 = 수업에서 여유로 내린 무거운 내용', '']
total = 0
for fl, (uid, un, rg) in enumerate(UNITS, 1):
    rooms = []
    for n in rg:
        L = importlib.import_module(f'l{n:02d}').L; pack, rep = build(L, seed0=20261123)
        assert not [r for r in rep['rows'] if r[5] == '❌'], (n, '❌')
        b = pack['boss']['vers']
        for i in range(len(b[0])):
            rooms.append(dict(hall=1 if i < 2 else 2, no=n, title=f'{n}차시 형성평가 {i + 1}', vers=[[eng(b[v][i])] for v in range(7)]))
        for m in L['mons']:
            mv = pack['mons'][m['id']]['vers']; title = re.sub(r'^문제 \d+ · ', '', m['title'])
            if m.get('hard'): rooms.append(dict(hall=3, no=n, title=f'{n}차시 산 · {title}', vers=[[eng(x) for x in v] for v in mv]))
            elif m.get('extra') and any(k in m['title'] for k in TOP.get(n, ())): rooms.append(dict(hall=4, no=n, title=f'{n}차시 도전 · {title}', vers=[[eng(x) for x in v] for v in mv]))
    rooms.sort(key=lambda r: (r['hall'], r['no']))
    hard = [r for r in rooms if r['hall'] == 3]
    for k, r in enumerate(rooms):
        r['id'] = f'q{k + 1:02d}'; r['boss'] = r is hard[-1]; r['sprite'] = 'castleboss:1' if r['boss'] else SPR[k % len(SPR)]
    data = [dict(id=r['id'], no=r['no'], hall=r['hall'], title=('👑 ' if r['boss'] else '') + r['title'], sprite=r['sprite'], boss=r['boss'], vers=r['vers']) for r in rooms]
    js = f'''// 🏰 공통수학1 성채 {fl}층 「{un}」 (📚 차시팩 #1 · 2026-12-06 · castle/gen_castle.py 로 만듦 · 손으로 고치지 않음)
// 방 하나 = 문제 하나 · 첫 시도 = 판 0 · 재도전 = 판 1 ~ 6 중 하나 · 문항 = docs/handoff/cm1/lessons 의 틀(정답 = 틀의 검산 + 차시 묶음 독립 검산)
(function () {{
  const DATA = {json.dumps(data, ensure_ascii=False)};
  const ROOMS = DATA.map((r) => ({{ id: r.id, no: r.no, title: r.title, sprite: r.sprite, boss: r.boss, hall: r.hall,
    make: (a, rng) => JSON.parse(JSON.stringify(r.vers[a ? 1 + Math.floor(rng() * 6) : 0])).map((q) => Object.assign(q, {{ ref: r.id.slice(1) }})) }}));
  const MONSTERS = Object.fromEntries(ROOMS.map((r) => [r.id, r]));
  DS.Lessons.register({{
    id: 'eval-cm1-{uid}', no: 0, eval: true, after: {rg[-1]}, floor: {fl}, subject: '공통수학1',
    title: {json.dumps(un, ensure_ascii=False)}, unit: '공통수학1 {un} · 성채 {fl}층', sheet: '',
    theme: '08-crypt', goal: '중단원을 스스로 점검한다', steps: [], monsters: MONSTERS,
    rooms: ROOMS.map(({{ id, no, title, boss, hall }}) => ({{ id, no, title, boss: !!boss, hall, photo: false }})), legacy: {{}},
    items(id, seed, attempt) {{ return MONSTERS[id].make(attempt, DS.Rng(`${{seed}}|${{id}}|${{attempt}}`)); }},
  }});
}})();
'''
    open(os.path.join(HERE, f'eval-cm1-{uid}.js'), 'w', encoding='utf8').write(js)
    total += len(rooms)
    md += [f'## {fl}층 · {un} — 방 {len(rooms)}개', '', '| 방 | 관 | 열리는 차시 | 제목 | 첫 시도(판 0) | 정답 |', '|---|---|---|---|---|---|']
    for r in data:
        q0 = r['vers'][0]
        ans = ' → '.join(str(x['answer'] if x['type'] != 'multi' else ','.join(x['options'][i] for i in x['answer'])) for x in q0)
        md.append(f"| {r['id']} | {r['hall']} | {r['no']} | {r['title']} | {q0[-1]['question'][:70].replace('|', '/').replace(chr(10), ' ')} | {ans[:60].replace('|', '/')} |")
    md.append('')
    print(f'{fl}층 {uid} {un}: 방 {len(rooms)} (관별 {[sum(r["hall"] == h for r in rooms) for h in (1, 2, 3, 4)]})')
open(os.path.join(HERE, 'castle-cm1.md'), 'w', encoding='utf8').write('\n'.join(md) + '\n')
print('모두', total, '방')
