from cm1lib import *
JS = lambda s, p: f'{s} ' + J(s, p)[len(str(s)):]      # 띄어 쓴 조사
from itertools import permutations
F = math.factorial
# 2026-12-06 다시 짬(선생님: 「이웃하게 · 이웃하지 않게」는 특성화고에 무거움 → 🌱 여유로) — 본문 = 자리가 정해진 경우 · 번갈아 서기 · 자동차 좌석(중단원 08)
def brute(a, b, cond):
    ppl = ['M'] * a + ['W'] * b; idx = list(range(a + b))
    return sum(1 for p in permutations(idx) if cond([ppl[i] for i in p]))
adj = lambda seq, ch, k: any(all(seq[i + j] == ch for j in range(k)) for i in range(len(seq) - k + 1))
alt = lambda s: all(s[i] != s[i + 1] for i in range(len(s) - 1))
NM = [('남학생', '여학생'), ('1학년 학생', '2학년 학생'), ('어른', '어린이'), ('선수', '코치'), ('선배', '후배')]
def prod(n, r): return ' × '.join(str(n - i) for i in range(r))
# 문제 1 · 맨 앞 · 양 끝
def m1a(v, rng):
    n = pick(v, rng, 5, lambda r: ri(r, 4, 8))
    return choice(rng, f'학생 {n}명이 한 줄로 설 때, 반장이 맨 앞에 서는 방법의 수를 구하는 식은?', f'{n-1}!', [f'{n}!', f'{n-1}', f'2 × {n-2}!'], f'반장 자리는 정해졌다 → 나머지 {n-1}명만 줄 세운다: {n-1}!.', chk=lambda: sum(1 for p in permutations(range(n)) if p[0] == 0) == F(n - 1))
def m1b(v, rng):
    n = pick(v, rng, 5, lambda r: ri(r, 4, 8)); k = pick(v, rng, 0, lambda r: r.randrange(3)); val = 2 * F(n - 2)
    who, who2 = [('부모님을 포함한 가족', '부모님'), ('선생님 2명을 포함한 동아리 회원', '선생님 2명'), ('주장과 부주장을 포함한 선수', '주장과 부주장')][k]
    return number(f'{who} {n}명이 한 줄로 설 때, {J(who2, "이가")} 양 끝에 서는 방법의 수는?', val, f'양 끝 두 자리 2! × 가운데 {n-2}명 {n-2}! = 2 × {F(n-2)}.', chk=lambda: sum(1 for p in permutations(range(n)) if {p[0], p[-1]} == {0, 1}) == val)
# 문제 2 · 일의 자리가 정해진 수
KW = {4: '네', 5: '다섯', 6: '여섯'}
def DG(v, rng, k0, lo, hi):
    return pick(v, rng, (k0, 1, 0), lambda r: (ri(r, lo, hi), r.choice([1, 2, 3]), r.choice([0, 1])))
def m2a(v, rng):
    k, s0, ev_ = DG(v, rng, 5, 4, 6); ds_ = list(range(s0, s0 + k)); pn = '짝수' if ev_ else '홀수'
    od = len([d for d in ds_ if d % 2 == (0 if ev_ else 1)]); val = od * F(k - 1)
    return number(f'숫자 {JS(", ".join(map(str, ds_)), "이가")} 하나씩 적힌 카드 {k}장을 모두 한 줄로 늘어놓아 {KW[k]} 자리 자연수를 만든다. 이 중 {pn}의 개수는?', val, f'일의 자리({pn}) {od}가지를 먼저 정하고, 나머지 {k-1}장을 줄 세운다: {od} × {k-1}!.', chk=lambda: sum(1 for p in permutations(ds_) if p[-1] % 2 == (0 if ev_ else 1)) == val)
def m2b(v, rng):
    k, s0, ev_ = DG(v, rng, 5, 5, 7); ds_ = list(range(s0, s0 + k)); pn = '짝수' if ev_ else '홀수'
    od = len([d for d in ds_ if d % 2 == (0 if ev_ else 1)]); val = od * math.perm(k - 1, 2)
    return number(f'숫자 {JS(", ".join(map(str, ds_)), "이가")} 하나씩 적힌 카드 {k}장 중에서 3장을 뽑아 한 줄로 늘어놓아 세 자리 자연수를 만든다. 이 중 {pn}의 개수는?', val, f'일의 자리({pn}) {od}가지 × 남은 {k-1}장 중 2장을 줄 세우기 {k-1} × {k-2}.', chk=lambda: sum(1 for p in permutations(ds_, 3) if p[-1] % 2 == (0 if ev_ else 1)) == val)
# 문제 3 · 번갈아 서기 (교과서 110쪽 문제 5 ⑵ 꼴)
def m3a(v, rng):
    a, k = pick(v, rng, (3, 0), lambda r: (ri(r, 3, 4), r.randrange(len(NM)))); A, B = NM[k]; val = F(a) * F(a - 1)
    return number(f'{A} {a}명과 {B} {a-1}명이 한 줄로 설 때, {J(A, "과와")} {J(B, "이가")} 번갈아 서는 방법의 수는?', val, f'{A} {a}명이 양 끝에 서는 모양 하나뿐 → {a}! × {a-1}! = {F(a)} × {F(a-1)}.', chk=lambda: brute(a, a - 1, alt) == val)
def m3b(v, rng):
    a, k = pick(v, rng, (3, 0), lambda r: (ri(r, 2, 4), r.randrange(len(NM)))); A, B = NM[k]; val = 2 * F(a) * F(a)
    return number(f'{A} {a}명과 {B} {a}명이 한 줄로 설 때, {J(A, "과와")} {J(B, "이가")} 번갈아 서는 방법의 수는?', val, f'맨 앞이 {A}인 경우와 {B}인 경우 2가지 → 2 × {a}! × {a}!.', chk=lambda: brute(a, a, alt) == val)
# 산: 자동차 좌석 (중단원 마무리 08 꼴)
GR = [('아버지와 어머니', '가족', '나머지 가족'), ('선생님 2명', '동아리 회원', '나머지 학생'), ('삼촌과 이모', '친척', '나머지 친척'), ('코치 2명', '팀 선수', '나머지 선수')]
def CAR(v, rng): return pick(v, rng, (3, 0), lambda r: (ri(r, 2, 5), r.randrange(len(GR))))
def cs_(v, rng):
    k, g = CAR(v, random.Random(rng.random() if v else 1)); n = k + 2; D2, grp, rest = GR[g]
    return k, n, D2, rest, f'운전석을 포함한 앞좌석이 2개, 뒷좌석이 {k}개인 자동차에 {J(D2, "을를")} 포함한 {grp} {n}명이 모두 타려고 한다. 운전은 {D2}만 할 수 있다.'
def seat_cnt(n, cond):  # 자리 0 = 운전석 · 1 = 앞 조수석 · 2 ~ = 뒷좌석 / 사람 0 · 1 = 운전할 수 있는 두 사람
    return sum(1 for p in permutations(range(n)) if cond(p))
def m4a(v, rng):
    k, n, D2, rest, s = cs_(v, rng); val = 2 * F(k)
    return number(f'{s} {J(D2, "이가")} 앞좌석에 앉고, {J(rest, "은는")} 뒷좌석에 앉는 방법의 수는?', val, f'앞좌석 2명 2! × 뒷좌석 {k}명 {k}! = 2 × {F(k)}.', chk=lambda: seat_cnt(n, lambda p: {p[0], p[1]} == {0, 1}) == val)
def m4b(v, rng):
    k, n, D2, rest, s = cs_(v, rng); val = 2 * F(n - 1)
    return number(f'{s} {D2} 중 한 사람이 운전석에 앉고, 나머지 {n-1}명은 남은 {n-1}개 좌석에 앉는 방법의 수는?', val, f'운전석 2가지 × 나머지 {n-1}명 {n-1}! = 2 × {F(n-1)}.', chk=lambda: seat_cnt(n, lambda p: p[0] in (0, 1)) == val)
# 🌱 여유: 이웃하게 · 이웃하지 않게 (선생님 12/6: 본문에서 내림)
def MW(v, rng, k=0): return pick(v, rng, [(3, 2), (4, 2)][k], lambda r: (lambda a: (a, 2 if a == 5 else ri(r, 2, 3)))(ri(r, 2, 5)))
def e1a(v, rng):
    a, b = MW(v, random.Random(rng.random() if v else 1))
    return choice(rng, f'남학생 {a}명과 여학생 {b}명을 한 줄로 세울 때, 여학생끼리 모두 이웃하게 세우려고 한다. 여학생 {b}명을 한 묶음으로 보면, 줄 세울 대상은 모두 몇 개인가?', f'{a + 1}개', [f'{a + b}개', f'{a}개', f'{b + 1}개'] if a != b else [f'{a + b}개', f'{a}개', f'{a + 2}개'], f'남학생 {a}명 + 여학생 묶음 1개.', chk=True)
def e1b(v, rng):
    a, b = MW(v, random.Random(rng.random() if v else 1)); val = F(a + 1) * F(b)
    return number(f'남학생 {a}명과 여학생 {b}명을 한 줄로 세울 때, 여학생 {b}명이 모두 이웃하게 서는 방법의 수는?', val, f'묶음까지 {a+1}개 줄 세우기 {a+1}! × 묶음 안 자리 바꾸기 {b}! = {F(a+1)} × {F(b)}.', chk=lambda: brute(a, b, lambda s: adj(s, 'W', b)) == val)
def e2a(v, rng):
    a = pick(v, rng, 4, lambda r: ri(r, 2, 9))
    return number(f'남학생 {a}명을 한 줄로 세웠을 때, 그 사이사이와 양 끝에 여학생이 설 수 있는 자리는 모두 몇 곳인가?', a + 1, f'사이 {a-1}곳 + 양 끝 2곳.', chk=True)
def e2b(v, rng):
    a, b = MW(v, random.Random(rng.random() if v else 1), 1)
    if b > a + 1: b = a
    val = F(a) * math.perm(a + 1, b)
    return number(f'남학생 {a}명과 여학생 {b}명을 한 줄로 세울 때, 여학생끼리 서로 이웃하지 않게 서는 방법의 수는?', val, f'남학생 먼저 {a}! × {a+1}곳 중 {b}곳에 여학생 줄 세우기 {prod(a + 1, b)}.', chk=lambda: brute(a, b, lambda s: not adj(s, 'W', 2)) == val)
L = dict(id='cm1-30', no=30, title='순열의 활용', unit='Ⅲ-1 경우의 수', pages='110 · 116 (중단원 08)', goal='자리가 정해진 경우와 번갈아 서는 경우의 순열의 수를 구할 수 있다.',
  review='29차시: n! 과 ₙPᵣ', intro='체육 시간에 줄을 서는데 반장은 맨 앞에 서야 한다 — 조건이 붙은 줄 세우기는 조건이 붙은 자리부터.',
  concepts=[dict(id='c1', title='자리가 정해진 경우', say='조건이 붙은 자리(맨 앞 · 양 끝 · 일의 자리 · 운전석)를 먼저 채우고, 남은 것을 남은 자리에 줄 세운다. 두 수를 곱한다(곱의 법칙).', check=dict(type='ox', q='학생 5명이 한 줄로 설 때, 반장이 맨 앞에 서는 방법의 수는 5! 이다.', ch=[], a='X', why='반장 자리는 정해졌다 → 나머지 4명만 줄 세운다: 4!.')),
            dict(id='c2', title='번갈아 서기', say='두 무리가 번갈아 서면 「남여남여…」처럼 자리 모양이 정해진다 → 각 무리 안에서 줄 세우는 수를 곱한다. 두 무리의 수가 같으면 어느 쪽이 맨 앞인지 2가지를 더 곱한다.', check=dict(type='ox', q='남학생 2명과 여학생 2명이 번갈아 서는 방법의 수는 2! × 2! = 4 이다.', ch=[], a='X', why='남여남여 · 여남여남 두 모양 → 2 × 2! × 2! = 8.'))],
  mons=[dict(id='m1', title='문제 1 · 맨 앞 · 양 끝', subs=[m1a, m1b]), dict(id='m2', title='문제 2 · 일의 자리가 정해진 수', subs=[m2a, m2b]), dict(id='m3', title='문제 3 · 번갈아 서기', subs=[m3a, m3b]),
        dict(id='m4', title='문제 4 · 자동차에 앉기', hard=True, subs=[m4a, m4b]),
        dict(id='m5', title='이웃하게 서기', extra=True, subs=[e1a, e1b]), dict(id='m6', title='이웃하지 않게 서기', extra=True, subs=[e2a, e2b])],
  boss=[(m1b, 'c1', 'm1'), (m2a, 'c1', 'm2'), (m3b, 'c2', 'm3'), (m4b, 'c1', 'm4')],
  hard_from='산 = 중단원 마무리 08번 꼴(자동차 좌석 · 본문에 어려운 문제가 없어 가져옴)',
  motion=[dict(title='정해진 자리부터 채운다', key='조건이 붙은 자리를 먼저 채우고, 남은 사람을 남은 자리에 줄 세운다.', scenes=['카드에 빈 의자 5개와 사람 칩 5개(하나는 왕관을 쓴 반장).', '반장 칩이 맨 앞 의자로 쏙 들어가며 「1가지」.', '남은 칩 4개가 남은 의자 4개에 자리를 바꾸며 「4!」 가 뜬다.', '「1 × 4! = 24」 가 강조된다.'], end='정해진 자리 먼저 → 나머지는 줄 세우기')],
  notes=['2026-12-06 선생님 결정: 「이웃하게 · 이웃하지 않게」는 본문에서 빼 🌱 여유 문제 2개로 내림(묶음 · 끼워 넣기를 단계로 안내하는 꼴 그대로).', '본문 = 맨 앞 · 양 끝(교과서 110 예제 1 ⑵ 꼴) · 일의 자리가 정해진 수 · 번갈아 서기(110 문제 5 ⑵ 꼴) · 산 = 중단원 08 자동차 좌석.', '모든 수는 사람 7명 이하에서 실제로 세어(전수 조사) 검산함.'])
def _boss_apart(L):
    """형성평가 글이 어느 판의 몬스터 글과도 · 다른 판 형성평가 글과도 겹치지 않게 (📚 12/6 검토 · cm1lib 는 그대로 · 맡긴 방 「형성평가 판 6 중복」)"""
    pk, _ = build(dict(L)); mq = {it['q'] for m in pk['mons'].values() for vs in m['vers'] for it in vs}
    def wrap(f):
        used = set()
        def g(v, rng):
            it = f(v, rng); assert it['q'] not in mq and it['q'] not in used; used.add(it['q']); return it
        return g
    L['boss'] = [(wrap(f), t, l) for f, t, l in L['boss']]
_boss_apart(L)
if __name__ == '__main__': write(L)
