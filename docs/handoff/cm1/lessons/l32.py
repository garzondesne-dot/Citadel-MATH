from cm1lib import *
from itertools import combinations
SB = str.maketrans("0123456789nr", "₀₁₂₃₄₅₆₇₈₉ₙᵣ")
Cn = lambda n, r: f'{str(n).translate(SB)}C{str(r).translate(SB)}'
C = math.comb
def m1a(v, rng):
    n, r = pick(v, rng, (7, 3), lambda rr: (ri(rr, 6, 12), ri(rr, 2, 4)))
    cnt = sum(1 for c in combinations(range(n), r) if 0 in c)
    return number(f'학생 {n}명 중에서 {r}명을 뽑을 때, 특정한 학생 1명을 반드시 포함하여 뽑는 방법의 수는?', C(n - 1, r - 1), f'그 학생은 이미 뽑혔다 → 남은 {n-1}명에서 {r-1}명: {Cn(n-1, r-1)}.', chk=lambda: cnt == C(n - 1, r - 1))
def m1b(v, rng):
    n, r = pick(v, rng, (7, 3), lambda rr: (ri(rr, 6, 10), ri(rr, 2, 4)))
    cnt = sum(1 for c in combinations(range(n), r) if 0 not in c)
    return number(f'학생 {n}명 중에서 {r}명을 뽑을 때, 특정한 학생 1명을 빼고 뽑는 방법의 수는?', C(n - 1, r), f'그 학생을 뺀 {n-1}명에서 {r}명: {Cn(n-1, r)}.', chk=lambda: cnt == C(n - 1, r))
def m2a(v, rng):
    a, b, x, y = pick(v, rng, (5, 4, 2, 2), lambda rr: (ri(rr, 3, 7), ri(rr, 3, 6), ri(rr, 1, 2), ri(rr, 1, 2)))
    return number(f'빨간 공 {a}개와 파란 공 {b}개가 있다. 공은 모두 서로 다르다. 빨간 공 {x}개와 파란 공 {y}개를 뽑는 방법의 수는?', C(a, x) * C(b, y), f'{Cn(a, x)} × {Cn(b, y)} = {C(a,x)} × {C(b,y)} (동시에 일어나므로 곱).', chk=True)
def m2b(v, rng):
    a, b, r = pick(v, rng, (4, 3, 2), lambda rr: (ri(rr, 3, 6), ri(rr, 3, 5), 2))
    cnt = sum(1 for c in combinations(range(a + b), r) if all(i < a for i in c) or all(i >= a for i in c))
    return number(f'남학생 {a}명, 여학생 {b}명 중에서 2명을 뽑을 때, 두 명의 성별이 같도록 뽑는 방법의 수는?', C(a, 2) + C(b, 2), f'남 2명 {C(a,2)} + 여 2명 {C(b,2)} (동시에 일어나지 않으므로 합).', chk=lambda: cnt == C(a, 2) + C(b, 2))
def m3a(v, rng):
    n = pick(v, rng, 6, lambda rr: ri(rr, 4, 20))
    return number(f'어느 세 점도 한 직선 위에 있지 않은 서로 다른 점 {n}개가 있다. 이 중 세 점을 꼭짓점으로 하는 삼각형의 개수는?', C(n, 3), f'세 점을 고르면 삼각형 하나 → {Cn(n, 3)}.', chk=True)
def m3b(v, rng):
    a, b = pick(v, rng, (4, 5), lambda rr: (ri(rr, 3, 6), ri(rr, 3, 7)))
    return number(f'가로로 평행한 직선 {a}개와 세로로 평행한 직선 {b}개가 서로 만난다. 이 직선들로 만들어지는 평행사변형의 개수는?', C(a, 2) * C(b, 2), f'가로 2개 {Cn(a,2)} × 세로 2개 {Cn(b,2)} = {C(a,2)} × {C(b,2)}.', chk=True)
# 🌱 여유: 「적어도」 = 전체 − 반대 (선생님 12/6: 본문에서 내림 · 전체 → 반대 → 적어도 순서로 안내)
def HB(v, rng): return pick(v, rng, (5, 4, 3), lambda rr: (ri(rr, 4, 6), ri(rr, 3, 5), 3))
def m4a(v, rng):
    a, b, r = HB(v, rng); return number(f'남학생 {a}명, 여학생 {b}명 중에서 {r}명을 뽑는 전체 방법의 수는?', C(a + b, r), f'{a+b}명에서 {r}명: {Cn(a+b, r)}.', chk=True)
def m4b(v, rng):
    a, b, r = HB(v, rng); return number(f'남학생 {a}명, 여학생 {b}명 중에서 {r}명을 뽑을 때, 남학생만 {r}명 뽑는 방법의 수는?', C(a, r), f'남학생 {a}명에서 {r}명: {Cn(a, r)}.', chk=True)
def m4c(v, rng):
    a, b, r = HB(v, rng)
    cnt = sum(1 for c in combinations(range(a + b), r) if any(i >= a for i in c))
    return number(f'남학생 {a}명, 여학생 {b}명 중에서 {r}명을 뽑을 때, 여학생이 적어도 1명 포함되도록 뽑는 방법의 수는?', C(a + b, r) - C(a, r), f'전체 {C(a+b,r)} − 남학생만 {C(a,r)} (「적어도」는 반대를 뺀다).', chk=lambda: cnt == C(a + b, r) - C(a, r))
# 산: 평행한 두 직선 위의 점으로 삼각형 (교과서 113 문제 5 · 중단원 11 꼴을 쉽게 · 종류별로 뽑기 + 합의 법칙)
def TL(v, rng): return pick(v, rng, (4, 3), lambda rr: (ri(rr, 3, 7), ri(rr, 2, 5)))
def tl_(v, rng):
    a, b = TL(v, random.Random(rng.random() if v else 1))
    return a, b, f'평행한 두 직선 l, m 이 있다. 직선 l 위에 서로 다른 점 {a}개, 직선 m 위에 서로 다른 점 {b}개가 있다. 이 {a+b}개의 점 중 세 점을 꼭짓점으로 하는 삼각형을 만들려고 한다.'
def h4a(v, rng):
    a, b, s = tl_(v, rng)
    return number(f'{s} 직선 l 위에서 점 2개, 직선 m 위에서 점 1개를 골라 만드는 삼각형의 개수는?', C(a, 2) * b, f'{Cn(a, 2)} × {Cn(b, 1)} = {C(a,2)} × {b} (동시에 고르므로 곱).', chk=lambda: sum(1 for c in combinations(range(a + b), 3) if sum(1 for i in c if i < a) == 2) == C(a, 2) * b)
def h4b(v, rng):
    a, b, s = tl_(v, rng); val = C(a, 2) * b + a * C(b, 2)
    return number(f'{s} 만들 수 있는 삼각형의 개수는? (단, 한 직선 위에 있는 세 점으로는 삼각형을 만들 수 없다)', val, f'l 에서 2개 · m 에서 1개 {C(a,2)*b} + l 에서 1개 · m 에서 2개 {a*C(b,2)} (합의 법칙).', chk=lambda: sum(1 for c in combinations(range(a + b), 3) if 0 < sum(1 for i in c if i < a) < 3) == val)
def ex1(v, rng):
    n = pick(v, rng, 6, lambda rr: ri(rr, 5, 14))
    return number(f'볼록 {n}각형의 대각선의 개수는?', C(n, 2) - n, f'꼭짓점 2개 고르기 {Cn(n,2)} = {C(n,2)} 에서 변 {n}개를 뺀다.', chk=lambda: C(n, 2) - n == n * (n - 3) // 2)
L = dict(id='cm1-32', no=32, title='조합의 활용', unit='Ⅲ-1 경우의 수', pages='113 · 중단원 115 ~ 117', goal='조합을 이용하여 여러 가지 경우의 수 문제를 해결할 수 있다.',
  review='31차시: ₙCᵣ = ₙPᵣ / r! · ₙCᵣ = ₙCₙ₋ᵣ', intro='동아리 7명 중 3명을 뽑는데 「회장은 꼭 가야 한다」는 조건이 붙으면 경우의 수는 어떻게 달라질까?',
  concepts=[dict(id='c1', title='조건이 붙은 뽑기', say='꼭 포함 → 미리 뽑아 두고 나머지에서 고른다. 제외 → 빼 놓고 고른다. 종류별로 뽑기 → 각각 구해 곱한다.', check=dict(type='ox', q='7명 중 3명을 뽑을 때 특정한 1명을 꼭 포함하는 방법의 수는 ₆C₂ 이다.', ch=[], a='O', why='그 1명은 정해졌으니 남은 6명에서 2명만 고른다.')),
            dict(id='c2', title='도형의 개수', say='점 2개를 고르면 선분 하나, 한 직선 위에 있지 않은 점 3개를 고르면 삼각형 하나 → 점을 고르는 조합의 수 = 도형의 개수. 고르는 순서는 상관없다.', check=dict(type='ox', q='어느 세 점도 한 직선 위에 있지 않은 서로 다른 점 5개로 만들 수 있는 삼각형의 개수는 ₅P₃ 이다.', ch=[], a='X', why='세 점을 고르는 순서는 상관없다 → ₅C₃ = 10.'))],
  mons=[dict(id='m1', title='문제 1 · 꼭 포함 / 제외', subs=[m1a, m1b]), dict(id='m2', title='문제 2 · 종류별로 뽑기', subs=[m2a, m2b]), dict(id='m3', title='문제 3 · 도형의 개수', subs=[m3a, m3b]),
        dict(id='m4', title='문제 4 · 두 직선 위의 점으로 삼각형', hard=True, subs=[h4a, h4b]),
        dict(id='m5', title='적어도 한 명', extra=True, subs=[m4a, m4b, m4c]), dict(id='m6', title='대각선의 개수', extra=True, subs=[ex1])],
  boss=[(m1a, 'c1', 'm1'), (m2a, 'c1', 'm2'), (m3a, 'c2', 'm3'), (h4a, 'c2', 'm4')],
  hard_from='산 = 중단원 수준(평행한 두 직선 위의 점으로 삼각형 · 종류별로 뽑기 + 합의 법칙 · 본문에 어려운 문제가 없어 넣음)',
  motion=[dict(title='점 고르기 = 도형 고르기', key='세 점을 고르면 삼각형 하나 — 고르는 순서는 상관없으니 조합.', scenes=['카드에 점 5개가 흩어져 있다.', '점 3개가 차례로 빛나며 선으로 이어져 삼각형이 생긴다.', '같은 세 점을 다른 순서로 눌러도 같은 삼각형이 겹쳐 보인다.', '「₅C₃ = 10」 이 뜨고 삼각형 10개가 작게 펼쳐진다.'], end='삼각형의 개수 = ₙC₃', at='c2')],
  notes=['Ⅲ 단원 마지막 차시 — 중단원 문제 유형(포함 · 제외 · 종류별 · 도형)을 모음.', '2026-12-06 선생님 결정: 「적어도」는 본문에서 빼 🌱 여유 문제로 내림(전체 → 남학생만 → 적어도 순서 3단계 안내) · 산 = 평행한 두 직선 위의 점으로 삼각형.'])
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
