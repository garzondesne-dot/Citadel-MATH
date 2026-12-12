"""막힌 13방: 다른 칸을 가리키는 글을 그 판의 값으로 바꿔 혼자 풀리게 함. 새 판 폴더로 씀."""
import json, os, re, sys, copy, datetime
ROOT = '/mnt/project-files/문항JSON'
FOLDER_RE = re.compile(r'^([MC]\d-\d+)-v(\d+(?:\.\d+)*)$')
NUMJ = {'0':1,'1':1,'2':0,'3':1,'4':0,'5':0,'6':1,'7':1,'8':1,'9':0}   # 받침 있음?
NUMRO = {'0':'으로','1':'로','2':'로','3':'으로','4':'로','5':'로','6':'으로','7':'로','8':'로','9':'로'}
def batchim(s):
    s = s.rstrip(' )」°')
    c = s[-1]
    if c.isdigit():
        if s.endswith('0'):   # 10 십 · 20 이십 · 100 백 · 1000 천
            if s.endswith('0000'): return 0  # 만 → 받침 있음? 만=ㄴ
            return 1 if not s.endswith('000') else 1
        return NUMJ[c]
    if '가' <= c <= '힣': return (ord(c) - 0xAC00) % 28 != 0
    return c.lower() in 'lmnr'   # x, y, i, b … 영어 이름 = 받침 없음(엘·엠·엔·알 은 있음)
def j(s, a, b):  # a = 받침 있을 때
    return f"{s} {a if batchim(s) else b}"
def ro(s):
    s2 = s.rstrip()
    c = s2[-1]
    if c.isdigit(): return f"{s2} {NUMRO[c] if not s2.endswith('0') else '으로'}"
    return f"{s2} {'으로' if batchim(s2) and not (('가'<=c<='힣') and (ord(c)-0xAC00)%28==8) else '로'}"

def steps(v): return {s['label']: s for s in v.get('steps', [])}
def A(v, k): return steps(v)[k]['a']

def soraid(fn):
    def run(p):
        for v in p['vers']:
            fn(v, steps(v))
    return run

@soraid
def c1_1_06(v, S):
    a = A(v, '졸개 1'); S['졸개 2']['q'] = S['졸개 2']['q'].replace('졸개 1 의 값을', j(f"x = {a}", '을', '를'))
    v['ctx'] = re.sub(r"(\d) 로 나눈", lambda m: ro(m.group(1)) + " 나눈", v['ctx'])
@soraid
def c1_2_12(v, S):
    m = re.match(r"(√\S+) [과와] (√\S+) [을를] 각각", S['졸개 1']['q'])
    S['졸개 2']['q'] = S['졸개 2']['q'].replace('졸개 1 의 두 수를', f"{m.group(1)} 과 {m.group(2)} 를 각각 i 를 써서 나타낸 두 수를") if m.group(1).endswith('3') else \
        S['졸개 2']['q'].replace('졸개 1 의 두 수를', j(f"{m.group(1)} {'과' if batchim(m.group(1)) else '와'} {m.group(2)}", '을', '를') + " 각각 i 를 써서 나타낸 두 수를")
@soraid
def c1_3_17(v, S):
    m = re.search(r"궤적은 (y = .+?) \(꼭짓점.*사다리는 (y = .+?) 이다", v['ctx'])
    S['졸개 2']['q'] = S['졸개 2']['q'].replace('졸개 1 의 이차방정식의',
        f"{j(m.group(1), '과', '와')} {m.group(2)} 를 같다고 놓아 얻은 이차방정식의".replace(f"{m.group(2)} 를", j(m.group(2), '을', '를')))
@soraid
def c1_4_21(v, S):
    m = re.search(r"조립제법으로 (.+? = 0) 의 세 근", S['졸개 1']['q'])
    S['졸개 2']['q'] = S['졸개 2']['q'].replace('졸개 1 의 세 근을 곱한 값', f"방정식 {m.group(1)} 의 세 근을 모두 곱한 값")
@soraid
def m2_2_14(v, S):
    S['졸개 2']['q'] = S['졸개 2']['q'].replace('졸개 1 의 식을', '㉠ 을 y = (x 의 식) 꼴로 나타낸 식을')
    S['졸개 3']['q'] = S['졸개 3']['q'].replace('졸개 2 의 방정식을', '㉠ 을 ㉡ 에 대입하여 얻은 방정식을')
@soraid
def m2_3_19(v, S):
    S['졸개 3']['q'] = S['졸개 3']['q'].replace('졸개 2 의 a 로', '두 다리가 평행하도록 a 를 정해')
@soraid
def m2_3_20(v, S):
    pts = re.search(r"두 점 (\(.+?\)), (\(.+?\))", S['졸개 1']['q'])
    S['졸개 2']['q'] = re.sub(r"y = \(졸개 1 의 기울기\)x \+ b 에 점 (\(.+?\)) 를",
        lambda m: f"직선 y = ax + b 가 두 점 {pts.group(1)}, {pts.group(2)} 를 지날 때, 기울기 a 를 구해 넣고 점 {m.group(1)} 를", S['졸개 2']['q'])
    for st in v['steps']:
        st['q'] = re.sub(r"(\(\s*[−\-]?\d+\s*,\s*[−\-]?\d+\s*\)) [을를]", lambda m: j(m.group(1), '을', '를'), st['q'])
@soraid
def m2_3_23(v, S):
    m = re.search(r"다리 하나는 (y = .+?), 다른 다리는 (y = .+?)\. ", v['ctx'])
    S['졸개 2']['q'] = S['졸개 2']['q'].replace('졸개 1 의 연립방정식을 풀어 x 의 값을 구하시오.',
        f"두 다리 {m.group(1)}, {j(m.group(2), '이', '가')} 만나는 점의 x 좌표를 구하시오.")
    S['졸개 3']['q'] = S['졸개 3']['q'].replace('y 의 값을 구하고, 두 식에 모두 넣어 확인하시오.',
        f"두 다리 {m.group(1)}, {j(m.group(2), '이', '가')} 만나는 점의 y 좌표를 구하고, 두 식에 모두 넣어 확인하시오.")
@soraid
def m3_1_04(v, S):
    m = re.match(r"(.+?) [을를] 정리하시오", S['졸개 1']['q'])
    S['졸개 3']['q'] = S['졸개 3']['q'].replace('졸개 1 의 식의', f"{m.group(1)} 의")
@soraid
def m3_5_29(v, S):
    m = re.search(r"끼인각이 (\d+)°", v['ctx'])
    S['졸개 2']['q'] = S['졸개 2']['q'].replace('졸개 1 의 각의 sin 값을', f"sin (180° − {m.group(1)}°) 의 값을")
@soraid
def m1_3_27(v, S):
    S['졸개 1']['q'] = S['졸개 1']['q'].replace(
        '개념 1 의 그림에서 l ∥ m 이고',
        '평행한 두 직선 l, m 이 다른 한 직선과 만날 때, l 위의 오른쪽 위 ∠b 와 m 위의 오른쪽 위 ∠f 는 동위각이다. l ∥ m 이고')
def m1_4_40(p):
    for v in p['vers']:
        v['ctx'] = v['ctx'].replace('몬스터 3 의 히스토그램', '이 히스토그램')
def m2_4_25_p03(p):
    for v in p['vers']:
        v['q'] = v['q'].replace('위 따라 하기의 두 삼각형에서',
                                '∠C = ∠F = 90° 인 두 직각삼각형 ABC, DEF 에서 AB = DE, AC = DF 이다.')
def m2_4_25_p05(p):
    for v in p['vers']:
        v['q'] = v['q'].replace('위 따라 하기의 그림에서',
                                '그림에서 점 P 는 ∠XOY 의 이등분선 위의 점이고, 점 A, B 는 P 에서 두 변 OX, OY 에 내린 수선의 발이다.')

def m2_4_25_p07(p):
    for v in p['vers']:
        v['ctx'] = v['ctx'].replace('개념 2 의 그림과 같은 거울. ∠B = 90°, AB = AD, DE ⊥ AC 이고',
            '직각삼각형 ABC 모양의 거울. ∠B = 90° 이고, 빗변 AC 위의 점 D 와 변 BC 위의 점 E 에 대하여 AB = AD, DE ⊥ AC,')

FIX = {('M2-4-25','P07'):m2_4_25_p07, ('C1-1-06','P08'):c1_1_06, ('C1-2-12','P08'):c1_2_12, ('C1-3-17','P08'):c1_3_17, ('C1-4-21','P08'):c1_4_21,
       ('M2-2-14','P09'):m2_2_14, ('M2-3-19','P08'):m2_3_19, ('M2-3-20','P08'):m2_3_20, ('M2-3-23','P08'):m2_3_23,
       ('M3-1-04','P08'):m3_1_04, ('M3-5-29','P08'):m3_5_29, ('M1-3-27','P10'):m1_3_27, ('M1-4-40','P10'):m1_4_40,
       ('M2-4-25','P03'):m2_4_25_p03, ('M2-4-25','P05'):m2_4_25_p05}

def ws_of(p, old_ws):
    v = p['vers'][0]
    if p.get('sec') == 'soraid':
        parts = [v.get('ctx', '')] + [f"{s['label']}: {s['q']}" for s in v['steps']]
        return ' / '.join(x for x in parts if x)
    return v['q']

def latest(fl):
    c = sorted(((tuple(int(x) for x in m.group(2).split('.')), n) for n in os.listdir(ROOT) if (m := FOLDER_RE.match(n)) and m.group(1) == fl))
    return c[-1][1]

def bump(folder):
    m = FOLDER_RE.match(folder); parts = m.group(2).split('.')
    if len(parts) == 1: parts.append('1')
    else: parts[-1] = str(int(parts[-1]) + 1)
    return f"{m.group(1)}-v{'.'.join(parts)}"

out_root = sys.argv[1]
floors = sorted({r[:5] if r[1] != '-' else r for r, _ in FIX} | set())
floors = sorted({'-'.join(r.split('-')[:2]) for r, _ in FIX})
log = []
for fl in floors:
    src = latest(fl); dst = bump(src)
    sp = os.path.join(ROOT, src)
    allf = [f for f in os.listdir(sp) if f.endswith('-all.json') or f.endswith(' 전체.json')][0]
    data = json.load(open(os.path.join(sp, allf), encoding='utf-8'))
    changed = set()
    for r in data['rooms']:
        for p in r['problems']:
            key = (r['room'], p['id'].split('-')[-1])
            if key in FIX:
                before = json.dumps(p, ensure_ascii=False)
                FIX[key](p)
                p['ws'] = ws_of(p, p.get('ws'))
                assert json.dumps(p, ensure_ascii=False) != before, key
                p['check'] = (p.get('check') or '') + ' · 혼자 풀리게 고침(차시팩 V11, 12-12)'
                changed.add(r['room'])
                for i, v in enumerate(p['vers']):
                    t = v.get('q') or ' | '.join([v.get('ctx', '')] + [s['q'] for s in v.get('steps', [])])
                    log.append(f"{p['id']} 판{i}: {t}")
    dp = os.path.join(out_root, dst); os.makedirs(dp, exist_ok=True)
    json.dump(data, open(os.path.join(dp, allf), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    for r in data['rooms']:
        if r['room'] in changed:
            json.dump(r, open(os.path.join(dp, r['room'] + '.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    open(os.path.join(dp, f'{fl} 고침 보고.md'), 'w', encoding='utf-8').write(
        f"# {dst} — {src} 에서 고친 것 (2026-12-12 · 차시팩 V11)\n\n바꾼 방: {', '.join(sorted(changed))}. 나머지 방은 {src} 와 같음.\n"
        "다른 칸(졸개 n · 개념 n 그림 · 따라 하기 · 몬스터 n)을 가리키던 글을 그 판의 값으로 바꿔 문항 하나만 떼어도 풀리게 함. 답 · 판 숫자는 그대로.\n")
    print(fl, src, '→', dst, sorted(changed))
open(os.path.join(out_root, 'log.txt'), 'w').write('\n'.join(log))
