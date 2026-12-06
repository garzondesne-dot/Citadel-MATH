from cm1lib import *
X = lambda cs, v='x': D(P(cs, v))
sol_ = lambda rs: ' 또는 '.join(f'x = {N(r)}' for r in sorted(set(rs)))
def SB(v, rng):
    b = pick(v, rng, 1, lambda r: ri(r, -2, 3)); p, q = pick(v, rng, (1, 2), lambda r: tuple(r.sample([1, 2, 3, 4], 2)))
    m, n = p * (-b - p) * -1, q * (-b - q) * -1     # x² + bx = m ⟺ (x − p)(x + b + p) = 0 → m = p(p + b)
    m, n = p * (p + b), q * (q + b)
    if m == n or 0 in (m, n) or max(abs(m), abs(n)) > 15 or len({p, -b - p, q, -b - q}) < 4: return SB(1, random.Random(rng.random()))   # 서로 다른 네 실근(중근 없이)
    return b, p, q, m, n
def ss(v, rng):
    b, p, q, m, n = SB(v, random.Random(rng.random() if v else 1)); core = X([1, b, 0]); e = pmul([1, -m], [1, -n])
    return b, p, q, m, n, core, e, f"사차방정식 ({core})² {'+' if e[1]>=0 else '−'} {abs(e[1])}({core}) {'+' if e[2]>=0 else '−'} {abs(e[2])} = 0 에서 {core} = X 로 놓으면"
def m1a(v, rng):
    b, p, q, m, n, core, e, s = ss(v, rng)
    return choice(rng, f'{s} X 의 값은?', f'X = {N(min(m,n))} 또는 X = {N(max(m,n))}', [f'X = {N(-max(m,n))} 또는 X = {N(-min(m,n))}', f'X = {N(m + n)} 또는 X = {N(m * n)}', f'X = {N(min(m,n))}'], f"{X(e, 'X')} = 0 을 인수분해 한다.", chk=lambda: pmul([1, -m], [1, -n]) == e)
def m1b(v, rng):
    b, p, q, m, n, core, e, s = ss(v, rng); rs = [p, -b - p, q, -b - q]
    return choice(rng, f'{s} X = {N(m)} 또는 X = {N(n)} 이다. 이 사차방정식의 해를 모두 구한 것은?', sol_(rs), [sol_([p, q]), sol_([-r for r in rs]) if sol_([-r for r in rs]) != sol_(rs) else sol_([p, q, p + q]), sol_([m, n])], f'{core} = {N(m)}, {core} = {N(n)} 두 이차방정식을 각각 푼다.', chk=lambda: all((r * r + b * r - m) * (r * r + b * r - n) == 0 for r in rs))
def R3(v, rng):
    while True:
        rs = pick(v, rng, (2, -1, 3), lambda r: tuple(r.sample([-4, -3, -2, -1, 1, 2, 3, 4], 3)))
        if sum(rs) != 0: return rs          # a = −(세 근의 합) ≠ 0 (a = 0 이면 「x² 항이 없는 식」이 되어 어색)
def cub(rs):
    c = [1]
    for r in rs: c = pmul(c, [1, -r])
    return c
def ks(v, rng):
    rs = R3(v, random.Random(rng.random() if v else 1)); cs = cub(rs); k = rs[0]
    fx = 'x³ + ax²' + ''.join(f" {'+' if c>0 else '−'} {D(P([abs(c)] + [0]*(3-i)))}" for i, c in enumerate(cs) if i >= 2 and c)
    return rs, cs, k, f'삼차방정식 {fx} = 0 의 한 근이 {N(k)} 일 때,'
def m2a(v, rng):
    rs, cs, k, s = ks(v, rng); return number(f'{s} 상수 a 의 값은?', cs[1], J(f'x = {N(k)}', '을를') + ' 대입하면 a 에 대한 일차방정식이 된다.', chk=lambda: peval(cs, k) == 0)
def m2b(v, rng):
    rs, cs, k, s = ks(v, rng)
    return choice(rng, f'삼차방정식 {X(cs)} = 0 의 한 근이 {N(k)} 일 때, 나머지 두 근은?', f'{N(min(rs[1:]))}, {N(max(rs[1:]))}', [f'{N(-max(rs[1:]))}, {N(-min(rs[1:]))}' if sorted(-r for r in rs[1:]) != sorted(rs[1:]) else f'{N(rs[1]+1)}, {N(rs[2]+1)}', f'{N(rs[1])}, {N(-rs[2])}', f'{N(rs[1] + rs[2])}, {N(rs[1] * rs[2])}'], J(X([1, -k]), '으로') + ' 조립제법 → 몫(이차식) = 0 을 푼다.', chk=lambda: all(peval(cs, r) == 0 for r in rs))
def BX(v, rng): return pick(v, rng, (3, 1, 2), lambda r: (ri(r, 2, 5), ri(r, 1, 3), ri(r, 2, 5)))
def xs(v, rng):
    x0, a, b = BX(v, random.Random(rng.random() if v else 1)); V = x0 * (x0 + a) * (x0 + b)
    return x0, a, b, V, f'가로, 세로, 높이가 각각 x, x + {a}, x + {b} 인 직육면체의 부피가 {V} 이다.'
def m3a(v, rng):
    x0, a, b, V, s = xs(v, rng); cs = padd(pmul(pmul([1, 0], [1, a]), [1, b]), [-V])
    return choice(rng, f'{s} x 에 대한 방정식을 세워 정리하면?', X(cs) + ' = 0', [X(padd(cs, [2 * V])) + ' = 0', X([1, a * b, a + b, -V]) + ' = 0', X([1, a + b, 0, -V]) + ' = 0'], f'x(x + {a})(x + {b}) = {V} 를 전개해 우변을 넘긴다.', chk=lambda: peval(cs, x0) == 0)
def m3b(v, rng):
    x0, a, b, V, s = xs(v, rng); return number(f'{s} x 의 값은? (단, x 는 양수)', x0, J(f'x = {x0}', '을를') + f' 넣으면 {x0} × {x0+a} × {x0+b} = {V}. x 가 양수일 때 부피는 x 가 커질수록 커지므로 답은 하나.', chk=lambda: x0 * (x0 + a) * (x0 + b) == V)
# 산: 원기둥 수조의 높이 (중단원 마무리 08번 꼴)
def CY(v, rng): return pick(v, rng, (5, 2), lambda r: (lambda h: (h, ri(r, 1, min(3, h - 1))))(ri(r, 3, 6)))   # 높이 = 반지름 = h, 남은 높이 g
def cy(v, rng):
    h, g = CY(v, random.Random(rng.random() if v else 1)); V = h * h * (h - g)
    return h, g, V, f'밑면의 반지름의 길이와 높이가 같은 원기둥 모양의 수조에 {V}π m³ 의 물을 부었더니, 수조의 위에서부터 {g} m 를 남기고 물이 채워졌다. 수조의 높이를 x m 라 할 때,'
def m4a(v, rng):
    h, g, V, s = cy(v, rng)
    return choice(rng, f'{s} 물이 채워진 부분의 부피를 x 로 나타내면?', f'πx²(x − {g})', [f'πx³ − {g}', f'πx(x − {g})²', f'π(x − {g})³', f'πx²(x + {g})'], f'밑면의 반지름 x, 물의 높이 x − {g} → (밑넓이) × (높이) = πx² × (x − {g}).', chk=True)
def m4b(v, rng):
    h, g, V, s = cy(v, rng); cs = [1, -g, 0, -V]
    return choice(rng, f'{s} x 에 대한 방정식을 세워 정리하면?', X(cs) + ' = 0', [X([1, -g, 0, V]) + ' = 0', X([1, g, 0, -V]) + ' = 0', X([1, 0, -g, -V]) + ' = 0'], f'πx²(x − {g}) = {V}π → 양변을 π 로 나누고 전개해 우변을 넘긴다.', chk=lambda: peval(cs, h) == 0)
def m4c(v, rng):
    h, g, V, s = cy(v, rng); Q = [1, h - g, h * (h - g)]
    return number(f'{s} 수조의 높이는 몇 m 인가?', h, f'{X([1, -g, 0, -V])} = 0 에서 x = {h} 이면 0 → ({X([1, -h])})({X(Q)}) = 0 · 이차식은 허근.', chk=lambda: pmul([1, -h], Q) == [1, -g, 0, -V] and Q[1] ** 2 - 4 * Q[2] < 0)
# 🌱 여유: x³ = 1 의 허근 ω (대단원 평가 09 꼴 · 선생님 2026-12-06 「본문에서 빼서 여유로」)
W = '방정식 x³ = 1 의 한 허근을 ω 라 할 때,'
def w1(v, rng):
    n = pick(v, rng, 3, lambda r: 3 * ri(r, 2, 9))
    return number(f'{W} ω{str(n).translate(SUP)} 의 값은?', 1, f'ω 는 x³ = 1 의 근 → ω³ = 1 → ω{str(n).translate(SUP)} = (ω³){str(n//3).translate(SUP)} = 1.', chk=True)
def w2(v, rng):
    t = v; q = ['ω² + ω + 1', '1 + ω + ω²', 'ω + ω² + 1', 'ω² + 1 + ω', '1 + ω² + ω', 'ω + 1 + ω²', 'ω(ω + 1) + 1'][t]
    return number(f'{W} x³ − 1 = (x − 1)(x² + x + 1) 임을 이용하여 {q} 의 값을 구하면?', 0, 'ω 는 허근이므로 x − 1 = 0 이 아닌 x² + x + 1 = 0 의 근이다.', chk=True)
def w3(v, rng):
    a, b = pick(v, rng, (10, 5), lambda r: (3 * ri(r, 1, 8) + 1, 3 * ri(r, 1, 8) + 2))
    return choice(rng, f'{W} ω{str(a).translate(SUP)} + ω{str(b).translate(SUP)} + 1 의 값은? (단, ω³ = 1, ω² + ω + 1 = 0)', '0', ['1', '3', '−1', 'ω'], f'ω{str(a).translate(SUP)} = ω, ω{str(b).translate(SUP)} = ω² (지수를 3 으로 나눈 나머지) → ω + ω² + 1.', chk=lambda: a % 3 == 1 and b % 3 == 2)
def ex1(v, rng):
    p, q = pick(v, rng, (1, 2), lambda r: tuple(sorted(r.sample([1, 2, 3, 4, 5], 2)))); A = [1, 0, -(p * p + q * q), 0, p * p * q * q]
    return number(f'사차방정식 {X(A)} = 0 의 네 근 중 가장 큰 근과 가장 작은 근의 곱은?', -q * q, f'(x² − {p*p})(x² − {q*q}) = 0 → x = ±{p}, ±{q} → {q} × (−{q}).', chk=lambda: all(peval(A, r) == 0 for r in (p, -p, q, -q)))
L = dict(id='cm1-21', no=21, title='삼차방정식과 사차방정식 (치환 · 활용)', unit='Ⅱ-3 여러 가지 방정식과 부등식', pages='78 · 92 ~ 93 (중단원 01 · 08)', goal='공통부분을 치환하여 사차방정식을 풀고, 삼차방정식을 활용하여 문제를 해결할 수 있다.',
  review='20차시: 인수분해 · 인수정리로 삼차 · 사차방정식 풀기', intro='식 안에 같은 덩어리가 두 번 보이면 한 문자로 묶는다. 부피 문제는 삼차방정식이 된다.',
  concepts=[dict(id='c1', title='공통부분이 있는 사차방정식', say='x² + bx 같은 공통부분을 X 로 놓아 X 에 대한 이차방정식을 풀고, X 값마다 x 에 대한 이차방정식을 다시 푼다.', check=dict(type='ox', q='x² + x = X 로 놓으면 (x² + x)² − 3(x² + x) + 2 = 0 은 X² − 3X + 2 = 0 이 된다.', ch=[], a='O', why='덩어리 x² + x 를 모두 X 로 바꾼다.')),
            dict(id='c2', title='삼차방정식의 활용', say='한 근을 알면 대입하여 계수를 구하고, 조립제법으로 나머지 근을 구한다. 부피 문제는 삼차방정식을 세워 조건(길이는 양수)에 맞는 근만 답으로 한다.', check=dict(type='ox', q='직육면체의 모서리의 길이를 구하는 방정식에서 음수인 근도 답이 될 수 있다.', ch=[], a='X', why='길이는 양수 → 양수인 근만.'))],
  mons=[dict(id='m1', title='문제 1 · 공통부분을 X 로', subs=[m1a, m1b]), dict(id='m2', title='문제 2 · 한 근을 알 때', subs=[m2a, m2b]), dict(id='m3', title='문제 3 · 직육면체의 부피', subs=[m3a, m3b]),
        dict(id='m4', title='문제 4 · 원기둥 수조의 높이', hard=True, subs=[m4a, m4b, m4c]), dict(id='m5', title='네 근 살펴보기', extra=True, subs=[ex1]),
        dict(id='m6', title='x³ = 1 의 허근 ω', extra=True, subs=[w1, w2, w3])],
  boss=[(m1a, 'c1', 'm1'), (m2a, 'c2', 'm2'), (m3b, 'c2', 'm3'), (m4b, 'c2', 'm4')],
  hard_from='산 = 중단원 마무리 08번 꼴(원기둥 수조 · 본문에 어려운 문제가 없어 가져옴) · ω(대단원 09)는 🌱 여유로 내림(선생님 2026-12-06)',
  motion=[dict(title='같은 덩어리는 X 로', key='(x² + x)² − 8(x² + x) + 12 = 0 → x² + x = X 로 놓으면 X² − 8X + 12 = 0.', scenes=['카드에 (x² + x)² − 8(x² + x) + 12 = 0 이 놓이고, 두 덩어리 x² + x 가 같은 색으로 빛난다.', '두 덩어리가 X 딱지로 바뀌어 X² − 8X + 12 = 0 이 된다.', 'X = 2, X = 6 이 나오고 딱지가 다시 x² + x 로 풀린다.', 'x² + x = 2 → x = 1, −2 · x² + x = 6 → x = 2, −3 네 근이 뜬다.'], end='공통부분 → X → 이차방정식 두 번', at='c1')],
  notes=['ω(x³ = 1 의 허근)는 선생님 결정(2026-12-06 · 특성화고에 무거움)으로 본문 몬스터에서 빼서 🌱 여유 문제(m6)로 내림 · 형성평가에서도 뺌.', '산 = 원기둥 수조(중단원 08 꼴 · 판 0 = 75π m³ · 2 m 남김 · 교과서 숫자와 다르게) — 남는 이차식은 늘 허근이라 양수인 근이 하나.', '문제 3 은 양수 근이 하나뿐(부피는 x 가 커질수록 커짐).'])
if __name__ == '__main__': write(L)
