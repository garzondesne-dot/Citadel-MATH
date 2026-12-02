# 📦 꾸러미 예시 팩 = 14차시 서버 팩(드라이브 08 「(14차시) 차시팩_v8_칸분리」 ex14.json · 엔진 꼴 v2) → 팩 도우미가 만드는 「입력판 꼴」로 (2026-12-02 · 📚 차시팩 #1)
#   바꾸는 것: 문항 칸 이름(question → q …) · 판 0 + 판 1 ~ 6 → vers · 형성평가 sets[1] + pool → vers · 🔑 열쇠 단계 · keys · help(덧칸) · 영상 · 그림 이름 뺌(sprite · theme = "")
#   그대로: 문항 글 · 보기 · 정답 · 풀이(sol) · 나의 풀이(say) · links · tags · 단계 순서 (수업 · 게시판에 쓰는 글 그대로)
#   쓰는 법: python3 make_pack14_kit.py <ex14.json> <출력.json>
import json, sys
src, out = sys.argv[1:3]
d = json.load(open(src, encoding='utf8'))


def q(x):
    t = x['type']; o = {'type': t, 'q': x['question']}
    if t == 'choice': o['a'] = str(x['answerIndex']); o['ch'] = x['choices']
    elif t == 'multi': o['a'] = ','.join(map(str, x['answer'])); o['ch'] = x['options']
    elif t == 'ox': o['a'] = 'O' if x['answer'] else 'X'; o['ch'] = []
    elif t == 'number': o['a'] = str(x['answer']); o['ch'] = []
    else: raise SystemExit(f'꼴 {t} — 예시 팩에는 choice · multi · ox · number 만')
    o['sol'] = x['solution']
    for k in ('say', 'why', 'groups'):
        if k in x: o[k] = x[k]
    return o


TT = {'intro': '도입 · 🔁 전시 확인', 'open': '도입 · 생각 열기'}
steps = []
for s in d['steps']:
    if s['id'] == 'key': continue  # 🔑 입장 열쇠 = 우리 앱 전용
    t = TT.get(s['id'], s['title'])
    if s['kind'] == 'monster': t = t.replace(' · ⚔ 소레이드', '')
    o = {'kind': s['kind'], 'id': s['id'], 'title': t}
    if s.get('say'): o['say'] = s['say']
    if s.get('img'): o['img'] = s['img']
    if s.get('later'): o['later'] = True
    steps.append(o)
mons = {}
for k, m in d['monsters'].items():
    vs = m['chain']['pool'] if m.get('chain') else [m['first']] + m['retry']['pool']
    assert vs[0] == m['first'] and len(vs) == 7, k
    mons[k] = {'title': m['title'].replace(' · ⚔ 소레이드', ''), 'sprite': '', **({'chain': True} if m.get('chain') else {}), 'vers': [[q(x) for x in v] for v in vs]}
b = d['boss']; n = b['items']; first = b['sets'][1]
assert len(first) == n and all(len(p) == 6 for p in b['pool'])
boss = {'title': b['title'], 'sprite': '', 'items': n, 'hpItems': b['hpItems'], 'tags': b['tags'], 'links': b['links'],
        'vers': [[q(x) for x in first]] + [[q(b['pool'][i][k]) for i in range(n)] for k in range(6)]}
pack = {'id': 'sample-14',  # 예시 id = 우리 서버 14차시 팩(ex-14)을 덮지 않게
        'no': 14, 'title': d['title'] + ' (꾸러미 예시)', 'unit': d['unit'], 'goal': d['goal'], 'theme': '', 'steps': steps, 'mons': mons, 'boss': boss, 'img': [], 'video': [], 'pct': 100}
json.dump(pack, open(out, 'w', encoding='utf8'), ensure_ascii=False, indent=1)
print('단계', len(steps), '· 몬스터', {k: (len(m['vers'][0]), len(m['vers'])) for k, m in mons.items()}, '· 형성평가', n, '문항 ×', len(boss['vers']), '판')
