# 📦 꾸러미 팩 도우미 v3 「출력 전 스스로 검사」를 사람 대신 돌려 보는 검사기 (2026-12-02 · 📚 차시팩 #1) — 예시 팩이 지침을 그대로 지키는지
#   쓰는 법: python3 check_pack.py <팩.json>   · 정답 계산은 하지 않음(정답 = 수업 · 서버에서 쓰던 그대로 · 14차시 독립 검산 = docs/handoff/pool-more)
import json, sys, re
d = json.load(open(sys.argv[1], encoding='utf8')); bad = []
ok = lambda c, m: c or bad.append(m)
SELF = ['위의', '앞에서', '앞 문제', '그림에서', '표에서', '(1)의', '(2)의', '학습지', '위 그림']
st = d['steps']; ids = [s['id'] for s in st]
ok(st[-1]['kind'] == 'boss' and sum(s['kind'] == 'boss' for s in st) == 1, '형성평가 단계 = 맨 끝 하나')
ok(ids.index('recap') == len(ids) - 2, 'recap = 형성평가 바로 앞')
mon = [s['id'] for s in st if s['kind'] == 'monster']; con = {s['id'] for s in st if s['kind'] == 'concept'}
ok(sorted(mon) == sorted(d['mons']), 'monster 단계 ↔ mons')
ok(len([m for m in mon if not next(s for s in st if s['id'] == m).get('later')]) <= 3, '수업 몬스터 3 이하')
ok(d['theme'] == '' and all(m['sprite'] == '' for m in d['mons'].values()) and d['boss']['sprite'] == '', '그림 이름 모두 ""')
b = d['boss']; n = len(b['vers'][0])
ok(b['items'] == n == len(b['tags']) == len(b['links']) and 1 <= b['hpItems'] <= n and 3 <= n <= 4, 'items · tags · links · hpItems · 3~4문항')
ok(all(t in con for t in b['tags']) and all(l == '' or l in d['mons'] for l in b['links']), 'tags = concept id · links = "" 또는 monster id')
for k, m in list(d['mons'].items()) + [('sum', b)]:
    vs = m['vers']; ok(3 <= len(vs) <= 7, f'{k} 판 수 {len(vs)} (판 0 + 판 1~6)')
    for v, items in enumerate(vs):
        ok(len(items) == len(vs[0]), f'{k} 판{v} 문항 수')
        for i, x in enumerate(items):
            tag = f'{k} 판{v} {i + 1}'
            ok(set(x) >= {'type', 'q', 'a', 'ch', 'sol'}, f'{tag} 다섯 칸')
            ok(x['type'] in ('choice', 'multi', 'ox', 'number'), f'{tag} 꼴 {x["type"]}')
            ok(x['type'] == vs[0][i]['type'], f'{tag} 꼴 = 판 0')
            ok(0 < len(x['sol']) <= 90, f'{tag} sol 길이 {len(x["sol"])}')
            ok(not any(w in x['q'] for w in SELF), f'{tag} 혼자 풀림 낱말')
            ok(not re.search(r'은\(는\)|는\(은\)|이\(가\)|을\(를\)', x['q'] + x['sol']), f'{tag} 자리표시 조사')
            if x['type'] in ('choice', 'multi'):
                a = [int(t) for t in x['a'].split(',')]
                ok(len(x['ch']) == len(set(x['ch'])) >= 2 and all(0 <= t < len(x['ch']) for t in a), f'{tag} 보기 · 정답 번호')
                ok(x['type'] == 'multi' or len(a) == 1, f'{tag} choice 정답 하나')
            else: ok(x['ch'] == [], f'{tag} ch = []')
            if v and k != 'sum': pass
        if v: ok(items != vs[0], f'{k} 판{v} = 판 0 복사')
    if m.get('chain'): ok(all(any('say' in x for x in items) for items in vs), f'{k} 소레이드 say')
n_all = sum(len(v) for m in list(d['mons'].values()) + [b] for v in m['vers'])
print(f'문항 {n_all} (판 0 ~ 6 모두) · 검사 어긋남 {len(bad)}')
for x in bad: print('  ✗', x)
sys.exit(1 if bad else 0)
