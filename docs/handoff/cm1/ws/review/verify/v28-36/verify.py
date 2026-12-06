"""28 ~ 36차시 독립 검산 — 팩 JSON 의 문항 글만 읽어 정답을 다시 구함(lNN.py 코드를 쓰지 않음)"""
import json, re, sys, math
from itertools import permutations, combinations, product
from math import comb, perm, factorial as F
OUT = __import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)), '..', '..', '..', '..', 'out')
SUPD = str.maketrans('⁰¹²³⁴⁵⁶⁷⁸⁹', '0123456789'); SUBD = str.maketrans('₀₁₂₃₄₅₆₇₈₉', '0123456789')
def ints(s): return [int(x) for x in re.findall(r'-?\d+', s.replace('−', '-'))]
def mats(s):
    """글 속 행렬 (a  b ; c  d) 모두 → [[...]]"""
    out = []
    for body in re.findall(r'\(([^()]*)\)', s):
        if ';' not in body and '  ' not in body: continue
        rows = [re.split(r'\s{2,}', r.strip()) for r in body.split(';')]
        try: out.append([[int(c.replace('−', '-')) for c in r] for r in rows])
        except ValueError: out.append(None)
    return out
def mm(a, b): return [[sum(a[i][k] * b[k][j] for k in range(len(b))) for j in range(len(b[0]))] for i in range(len(a))]
def madd(a, b, s=1): return [[x + s * y for x, y in zip(r, q)] for r, q in zip(a, b)]
def M(m): return '(' + ' ; '.join('  '.join(str(x).replace('-', '−') for x in r) for r in m) + ')'
def ndiv(n): return sum(1 for t in range(1, n + 1) if n % t == 0)
def supv(s):  # '2³ × 3²' → 72
    v = 1
    for b, e in re.findall(r'(\d+)([⁰¹²³⁴⁵⁶⁷⁸⁹]*)', s): v *= int(b) ** (int(e.translate(SUPD)) if e else 1)
    return v
def factv(s):  # '6! / 3!' · '6! × 3!' · '4!' · '2 × 3!' · '4'
    s = s.replace(' ', '')
    t = re.sub(r'(\d+)!', lambda m: f'F({m.group(1)})', s).replace('×', '*').replace('/', '//')
    return eval(t)
R = {}   # 차시 → [(정규식, 풀이(q, it) → 정답 글자 또는 값)]
def num(f): return ('num', f)
def ch_val(f, valf): return ('val', f, valf)      # 보기 값이 f(q) 와 같은 것이 정답 · 하나뿐이어야
def ch_txt(f): return ('txt', f)                  # 정답 보기 글자
# ── 28 ──
def digits_after(q): return ints(q.split('숫자')[1].split('하나씩')[0])
R[28] = [
 (r'소인수분해', ch_val(lambda q: ints(q)[0], supv)),
 (r'의 양의 약수의 개수', num(lambda q: ndiv(ints(q)[0]))),
 (r'세 자리 자연수 중 짝수', num(lambda q: sum(1 for p in permutations(digits_after(q), 3) if p[0] and p[2] % 2 == 0))),
 (r'세 자리 자연수의 개수', num(lambda q: sum(1 for p in permutations(digits_after(q), 3) if p[0]))),
 (r'이웃한 칸은 서로 다른', num(lambda q: (lambda n, k: sum(1 for t in product(range(k), repeat=n) if all(t[i] != t[i+1] for i in range(n-1))))(*[int(x) for x in re.findall(r'(\d+)개의 칸을 (\d+)가지', q)[0]]))),
 (r'모두 서로 다른 색', num(lambda q: (lambda n, k: perm(k, n))(*[int(x) for x in re.findall(r'(\d+)개의 칸을 (\d+)가지', q)[0]]))),
 (r'바로 집으로', num(lambda q: (lambda a, b, c: a * b * c)(*ints(q)[:3]))),
 (r'거쳐도 되고', num(lambda q: (lambda a, b, c: a * b + c)(*ints(q)[:3]))),
 (r'서점을 거쳐 학교로 가는', num(lambda q: (lambda a, b, c: a * b)(*ints(q)[:3]))),
]
# ── 29 ──
def Pv(q): n, r = re.findall(r'([₀-₉]+)P([₀-₉]+)', q)[0]; return int(n.translate(SUBD)), int(r.translate(SUBD))
R[29] = [
 (r'^[₀-₉]+P[₀-₉]+ 의 값', num(lambda q: perm(*Pv(q)))),
 (r'ₙP₂ =', num(lambda q: [n for n in range(2, 60) if n * (n - 1) == ints(q.split('=')[1])[0]][0])),
 (r'^\d+! ÷', num(lambda q: (lambda a, b: F(a) // F(b))(*ints(q)[:2]))),
 (r'^\d+! 의 값', num(lambda q: F(ints(q)[0]))),
 (r'계승\(!\)을 써서', ch_val(lambda q: perm(*Pv(q)), factv)),
 (r'뽑아 한 줄로 세우는', num(lambda q: perm(*ints(q)[:2]))),
 (r'회장 1명, 부회장 1명', num(lambda q: perm(ints(q)[0], 3 if '총무' in q else 2))),
 (r'풀어 쓰면', ch_txt(lambda q: f'n(n − 1)(n − 2) = {ints(q.split("=")[1])[0]}n(n − 1)')),
 (r'나누면', ch_txt(lambda q: f'n − 2 = {ints(q.split("=")[1])[0]}')),
 (r'n 의 값은\? \(단', num(lambda q: [n for n in range(3, 99) if perm(n, 3) == ints(q.split("=")[1])[0] * perm(n, 2)][0])),
 (r'모두 (꽂|거|세우)|한 줄로 세우는 방법의 수는\?$', num(lambda q: F(ints(q)[0]))),
]
# ── 30 ──
NMS = ['남학생', '여학생', '1학년 학생', '2학년 학생', '어른', '어린이', '선수', '코치', '선배', '후배']
def two_groups(q):
    a, b = [int(x) for x in re.findall(r'(\d+)명', q)[:2]]; return a, b
def cnt_alt(a, b):
    return sum(1 for p in set(permutations('M' * a + 'W' * b)) if all(p[i] != p[i+1] for i in range(len(p) - 1))) * F(a) * F(b)
def cnt_adj(a, b): return sum(1 for p in set(permutations('M' * a + 'W' * b)) if 'W' * b in ''.join(p)) * F(a) * F(b)
def cnt_nonadj(a, b): return sum(1 for p in set(permutations('M' * a + 'W' * b)) if 'WW' not in ''.join(p)) * F(a) * F(b)
def cards(q): return ints(q.split('숫자')[1].split('하나씩')[0])
def par(q): return 0 if '짝수의 개수' in q else 1
def car(q):
    k = int(re.findall(r'뒷좌석이 (\d+)개', q)[0]); n = int(re.findall(r'(\d+)명이 모두', q)[0]); assert n == k + 2; return k, n
def seats(n, cond): return sum(1 for p in permutations(range(n)) if cond(p))  # p[자리] = 사람 · 자리 0 운전석 · 1 조수석 · 사람 0,1 = 운전 가능
R[30] = [
 (r'반장이 맨 앞에 서는 방법의 수를 구하는 식', ch_val(lambda q: F(ints(q)[0] - 1), factv)),
 (r'양 끝에 서는', num(lambda q: (lambda n: sum(1 for p in permutations(range(n)) if {p[0], p[-1]} == {0, 1}))(int(re.findall(r'(\d+)명이 한 줄', q)[0])))),
 (r'모두 한 줄로 늘어놓아', num(lambda q: sum(1 for p in permutations(cards(q)) if p[-1] % 2 == par(q)))),
 (r'3장을 뽑아 한 줄로', num(lambda q: sum(1 for p in permutations(cards(q), 3) if p[-1] % 2 == par(q)))),
 (r'번갈아', num(lambda q: cnt_alt(*two_groups(q)))),
 (r'앞좌석에 앉고', num(lambda q: (lambda k, n: seats(n, lambda p: {p[0], p[1]} == {0, 1}))(*car(q)))),
 (r'운전석에 앉고', num(lambda q: (lambda k, n: seats(n, lambda p: p[0] in (0, 1)))(*car(q)))),
 (r'한 묶음으로 보면', ch_txt(lambda q: f'{two_groups(q)[0] + 1}개')),
 (r'모두 이웃하게 서는', num(lambda q: cnt_adj(*two_groups(q)))),
 (r'설 수 있는 자리는', num(lambda q: ints(q)[0] + 1)),
 (r'이웃하지 않게', num(lambda q: cnt_nonadj(*two_groups(q)))),
]
# ── 31 ──
def Cv(q): n, r = re.findall(r'([₀-₉]+)C([₀-₉]+)', q)[0]; return int(n.translate(SUBD)), int(r.translate(SUBD))
def rel_ok(opt, n, r):
    t = opt.replace(' ', '')
    t = re.sub(r'([₀-₉]+)C([₀-₉]+)', lambda m: f'comb({m.group(1).translate(SUBD)},{m.group(2).translate(SUBD)})', t)
    t = re.sub(r'([₀-₉]+)P([₀-₉]+)', lambda m: f'perm({m.group(1).translate(SUBD)},{m.group(2).translate(SUBD)})', t)
    t = re.sub(r'(\d+)!', r'F(\1)', t).replace('×', '*').replace('=', '==')
    return eval(t)
R[31] = [
 (r'^[₀-₉]+C[₀-₉]+ 의 값', num(lambda q: comb(*Cv(q)))),
 (r'사이의 관계로 옳은', ('pred', lambda q, o: rel_ok(o, *Cv(q)))),
 (r'ₙC₂ =', num(lambda q: [n for n in range(2, 60) if comb(n, 2) == ints(q.split('=')[1])[0]][0])),
 (r'대표 \d+명을 뽑는', num(lambda q: comb(*ints(q)[:2]))),
 (r'악수|경기를 할 때', num(lambda q: comb(ints(q)[0], 2))),
 (r'아직 줄은', num(lambda q: (lambda a, b, x, y: comb(a, x) * comb(b, y))(*ints(q)[:4]))),
 (r'세우는 방법까지', num(lambda q: (lambda a, b, x, y: comb(a, x) * comb(b, y) * F(x + y))(*ints(q)[:4]))),
 (r'선분의 개수', num(lambda q: comb(ints(q)[0], 2))),
]
# ── 32 ──
def lines(q): a, b = [int(x) for x in re.findall(r'서로 다른 점 (\d+)개', q)[:2]]; return a, b
R[32] = [
 (r'반드시 포함', num(lambda q: (lambda n, r: sum(1 for c in combinations(range(n), r) if 0 in c))(*ints(q)[:2]))),
 (r'빼고 뽑는', num(lambda q: (lambda n, r: sum(1 for c in combinations(range(n), r) if 0 not in c))(*ints(q)[:2]))),
 (r'빨간 공', num(lambda q: (lambda a, b, x, y: comb(a, x) * comb(b, y))(*ints(q)[:4]))),
 (r'성별이 같도록', num(lambda q: (lambda a, b: sum(1 for c in combinations(range(a + b), 2) if (c[0] < a) == (c[1] < a)))(*ints(q)[:2]))),
 (r'어느 세 점도', num(lambda q: comb(ints(q)[0], 3))),
 (r'평행사변형', num(lambda q: (lambda a, b: comb(a, 2) * comb(b, 2))(*ints(q)[:2]))),
 (r'점 2개, 직선 m 위에서 점 1개', num(lambda q: (lambda a, b: sum(1 for c in combinations(range(a + b), 3) if sum(i < a for i in c) == 2))(*lines(q)))),
 (r'만들 수 있는 삼각형의 개수', num(lambda q: (lambda a, b: sum(1 for c in combinations(range(a + b), 3) if 0 < sum(i < a for i in c) < 3))(*lines(q)))),
 (r'전체 방법의 수', num(lambda q: comb(sum(ints(q)[:2]), ints(q)[2]))),
 (r'남학생만', num(lambda q: comb(ints(q)[0], ints(q)[2]))),
 (r'적어도', num(lambda q: (lambda a, b, r: sum(1 for c in combinations(range(a + b), r) if any(i >= a for i in c)))(*ints(q)[:3]))),
 (r'대각선', num(lambda q: (lambda n: sum(1 for c in combinations(range(n), 2) if (c[1] - c[0]) % n not in (1, n - 1)))(ints(q)[0]))),
]
# ── 33 ──
def ijf(nm):
    e = nm.replace('²', '**2').replace('−', '-'); e = re.sub(r'(\d)([ij])', r'\1*\2', e).replace('ij', 'i*j')
    return lambda i, j: eval(e, {}, dict(i=i, j=j))
def piece(q):
    g = re.findall(r'i ≥ j 이면 aᵢⱼ = (.+?), i < j 이면 aᵢⱼ = (.+?) 로', q)[0]; f1, f2 = ijf(g[0]), ijf(g[1])
    return lambda i, j: f1(i, j) if i >= j else f2(i, j)
R[33] = [
 (r'몇 × 몇 행렬', ch_txt(lambda q: (lambda m: f'{len(m)} × {len(m[0])} 행렬')(mats(q)[0]))),
 (r'^행렬 .* 성분은', num(lambda q: (lambda m, ij: m[ij[0] - 1][ij[1] - 1])(mats(q)[0], ints(q.split('의 (')[1])[:2]))),
 (r'aᵢⱼ = .* 일 때, A 의 \(', num(lambda q: ijf(re.findall(r'aᵢⱼ = (.+?) 일 때', q)[0])(*ints(q.rsplit('A 의 (', 1)[1])[:2]))),
 (r'일 때, 행렬 A 는', ch_txt(lambda q: (lambda f: M([[f(i, j) for j in (1, 2)] for i in (1, 2)]))(ijf(re.findall(r'aᵢⱼ = (.+?) 일 때', q)[0])))),
 (r'\(x  ', num(lambda q: (lambda m: m[0][0] + m[1][1])(mats(q)[1]))),
 (r'\(x \+ y', num(lambda q: (lambda m: (m[0][0] + m[1][1]) // 2)(mats(q)[1]))),
 (r'a₁₂ 의 값', num(lambda q: piece(q)(1, 2))),
 (r'모든 성분의 합', num(lambda q: (lambda f: sum(f(i, j) for i in (1, 2) for j in (1, 2)))(piece(q)))),
 (r'매점', num(lambda q: mats(q)[0][1][0] if re.search(r'나 매점의 (\S+) 판매량', q).group(1) == re.search(r'제1열은 (\S+), 제2열', q).group(1) else mats(q)[0][1][1])),
]
# ── 34 ──
def AB(q): ms = mats(q); return ms[0], ms[1]
def tot(m): return sum(sum(r) for r in m)
R[34] = [
 (r'일 때, A \+ B 는', ch_txt(lambda q: M(madd(*AB(q))))),
 (r'일 때, A − B 는', ch_txt(lambda q: M(madd(*AB(q), -1)))),
 (r'행렬 −?\d+A 의 모든 성분의 합', num(lambda q: int(re.findall(r'행렬 (−?\d+)A', q)[0].replace('−', '-')) * tot(mats(q)[0]))),
 (r'A − B 의 \(1, 2\)', num(lambda q: (lambda A, B, k: k * A[0][1] - B[0][1])(*AB(q), int(re.findall(r'행렬 (\d+)A', q)[0])))),
 (r'A \+ X = B', ch_txt(lambda q: M(madd(AB(q)[1], AB(q)[0], -1)))),
 (r'A \+ X = O', num(lambda q: -mats(q)[0][1][1])),
 (r'일 때, \dX 는', ch_txt(lambda q: M(madd(AB(q)[1], AB(q)[0], -1)))),
 (r'행렬 X 의 모든 성분의 합', num(lambda q: (lambda A, B, k: tot(madd(B, A, -1)) // k if tot(madd(B, A, -1)) % k == 0 else None)(*AB(q), int(re.findall(r'(\d)X \+ A', q)[0])))),
 (r'A \+ B = B \+ A', ('ox', lambda q: 'O' if madd(*AB(q)) == madd(AB(q)[1], AB(q)[0]) else 'X')),
]
# ── 35 ──
def shp(q): return [tuple(int(x) for x in t) for t in re.findall(r'(\d) × (\d) 행렬', q)[:2]]
R[35] = [
 (r'곱 AB 는 몇 × 몇', ch_txt(lambda q: (lambda s: f'{s[0][0]} × {s[1][1]} 행렬')(shp(q)))),
 (r'계산할 수 있다', ('ox', lambda q: 'O' if shp(q)[0][1] == shp(q)[1][0] else 'X')),
 (r'1 × 1 행렬이다', num(lambda q: mm(*AB(q))[0][0])),
 (r'2 × 2 행렬이다. AB 의 모든', num(lambda q: tot(mm(*AB(q))))),
 (r'뜻하는 것', ch_txt(lambda q: '1모둠이 낸 금액')),
 (r'곱 AB 의 \(2, 1\) 성분은', num(lambda q: (lambda Q, P: Q[1][0] * P[0][0] + Q[1][1] * P[1][0])(*[[[int(x) for x in re.findall(r'(\d+)모둠은 김밥 (\d+)줄과 음료 (\d+)병', q)[i][1:]] for i in range(2)], [[int(re.findall(r'김밥 한 줄은 (\d+)원', q)[0])], [int(re.findall(r'음료 한 병은 (\d+)원', q)[0])]]]))),
 (r'AB 의 \(\d, \d\) 성분', num(lambda q: (lambda ij: mm(*AB(q))[ij[0] - 1][ij[1] - 1])(ints(q.split('AB 의 (')[1])[:2]))),
 (r'일 때, AB 는', ch_txt(lambda q: M(mm(*AB(q))))),
]
# ── 36 ──
E = [[1, 0], [0, 1]]
def pw(A, n):
    R_ = E
    for _ in range(n): R_ = mm(R_, A)
    return R_
R[36] = [
 (r'BA 의 \(1, 1\)', num(lambda q: mm(AB(q)[1], AB(q)[0])[0][0])),
 (r'AB = BA 이다', ('ox', lambda q: 'O' if mm(*AB(q)) == mm(AB(q)[1], AB(q)[0]) else 'X')),
 (r'A² = AA 의', num(lambda q: (lambda ij: pw(mats(q)[0], 2)[ij[0] - 1][ij[1] - 1])(ints(q.split('AA 의 (')[1])[:2]))),
 (r'일 때, (AE|EA|AE²) 는', ch_txt(lambda q: M(mats(q)[0]))),
 (r'일 때, A \+ E 는', ch_txt(lambda q: M(madd(mats(q)[0], E)))),
 (r'\(A \+ E\)²', num(lambda q: pw(madd(mats(q)[0], E), 2)[0][0])),
 (r'규칙을 찾으면', num(lambda q: pw(mats(q)[0], int(re.findall(r'A([⁰¹²³⁴⁵⁶⁷⁸⁹]+) 의 \(1, 2\)', q)[0].translate(SUPD)))[0][1])),
 (r'A² 의 \(1, 2\)', num(lambda q: pw(mats(q)[0], 2)[0][1])),
 (r'A³ 의 \(1, 2\)', num(lambda q: pw(mats(q)[0], 3)[0][1])),
]

def run(no, show0=False):
    P = json.load(open(f'{OUT}/cm1-{no:02d}.json'))
    groups = [(k, m['vers']) for k, m in P['mons'].items()] + [('b', P['boss']['vers'])]
    bad = []; n = 0; v0rows = []; perkey = {}
    for key, vers in groups:
        for v, items in enumerate(vers):
            for i, it in enumerate(items):
                q = it['q']; tag = f'{key}-{i+1}'
                rule = next((r for pat, r in R[no] if re.search(pat, q)), None)
                if rule is None: bad.append((tag, v, '규칙 없음', q[:60])); continue
                n += 1
                try:
                    if rule[0] == 'num': exp = str(rule[1](q)); got = it['a']
                    elif rule[0] == 'ox': exp = rule[1](q); got = it['a']
                    elif rule[0] == 'txt': exp = rule[1](q); got = it['ch'][int(it['a'])]
                    elif rule[0] == 'val':
                        target = rule[1](q); vals = [rule[2](c) for c in it['ch']]
                        hits = [j for j, x in enumerate(vals) if x == target]
                        exp = str(hits); got = str([int(it['a'])])
                    elif rule[0] == 'pred':
                        hits = [j for j, c in enumerate(it['ch']) if rule[1](q, c)]; exp = str(hits); got = str([int(it['a'])])
                except Exception as e: exp = f'오류 {e!r}'; got = it['a']
                if it['type'] in ('choice',) and rule[0] == 'txt' and it['ch'].count(exp) != 1: bad.append((tag, v, '보기 겹침/없음', exp))
                ok = exp == got
                if not ok: bad.append((tag, v, f'팩 {got} ≠ 다시 푼 값 {exp}', q[:80]))
                perkey.setdefault(tag, []).append(ok)
                if v == 0: v0rows.append((tag, it['type'], it['ch'][int(it['a'])] if it['type'] == 'choice' else it['a'], exp if rule[0] != 'val' and rule[0] != 'pred' else it['ch'][int(it['a'])], ok))
    # 같은 판에 몬스터 · 형성평가 같은 글 / 형성평가 판 0 = 몬스터 판 0
    m0 = {it['q'] for k, m in P['mons'].items() for it in m['vers'][0]}
    for v, items in enumerate(P['boss']['vers']):
        for i, it in enumerate(items):
            if v == 0 and it['q'] in m0: bad.append((f'b-{i+1}', 0, '형성평가 판 0 = 몬스터 판 0 글', ''))
            same_v = {x['q'] for k, m in P['mons'].items() for x in m['vers'][v]}
            if it['q'] in same_v: bad.append((f'b-{i+1}', v, '같은 판 몬스터와 같은 글', it['q'][:50]))
        qs = [x['q'] for x in items]
        if len(set(qs)) != len(qs): bad.append(('b', v, '형성평가 한 판 안 겹침', ''))
    for i in range(len(P['boss']['vers'][0])):
        qs = [P['boss']['vers'][v][i]['q'] for v in range(7)]
        if len(set(qs)) != 7: bad.append((f'b-{i+1}', '-', '형성평가 판끼리 같은 글', ''))
    print(f'{no}차시: 다시 푼 문항 {n} · 어긋남 {len(bad)}')
    for b in bad[:12]: print('   ', b)
    return v0rows, perkey, bad
if __name__ == '__main__':
    for no in [int(x) for x in sys.argv[1:]] or range(28, 37):
        rows, pk, bad = run(no)
        if '-v' in sys.argv: pass
