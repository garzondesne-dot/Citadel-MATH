#!/usr/bin/env python3
"""중 1 · Ⅰ-1 소인수분해 — 문항 은행 시범 단원 (🌊 설계 2 방 · 2026-12-06)
교과서 원문이 아니라 같은 유형으로 새로 지은 문항. 유형 틀 하나 = 레코드 하나(판 0 ~ 6).
실행: PYTHONPATH=. python3 units/m1_01.py  → out/qb-m1-01.json · .md
"""
from qblib import *

U = 'm1-01'
unit(U, 1, '소인수분해', dict(s1='소수와 합성수', s2='거듭제곱', s3='소인수분해', s4='약수 구하기', s5='최대공약수', s6='최소공배수'))
S1, S2 = ['9수01-01'], ['9수01-02']      # 성취기준 코드는 교육과정 원문으로 다시 맞춰 볼 것(README)

PRIMES = [p for p in range(2, 100) if is_prime(p)]
TRICKY = [39, 49, 51, 57, 63, 77, 87, 91, 93]          # 소수처럼 보이는 합성수

# ── s1 소수와 합성수 ──
@qtype(f'{U}-t01', '소수인지 O/X', 's1', S1, '기초', miscon=['odd-is-prime'], small=True)
def t01(v, rng):
    truth = v % 2 == 1
    n = 91 if v == 0 else rng.choice([p for p in PRIMES if p > 20]) if truth else rng.choice(TRICKY)
    d = min(p for p in range(2, n + 1) if n % p == 0)
    sol = f'{n}의 약수는 1과 {n}뿐이므로 소수이다.' if truth else f'{n} = {d} × {n // d} 이므로 합성수이다.'
    return ox(f'{J(n, "은는")} 소수이다.', truth, sol, chk=lambda: is_prime(n) == truth)

@qtype(f'{U}-t02', '소수 하나 고르기', 's1', S1, '기초', miscon=['odd-is-prime'])
def t02(v, rng):
    p, ws = pick(v, rng, (43, [51, 57, 49]), lambda r: (r.choice([q for q in PRIMES if q > 20]), r.sample(TRICKY, 3)))
    return choice(rng, '다음 중 소수인 것은?', p, ws, f'{p}의 약수는 1과 {p}뿐이다. 나머지는 1과 자기 자신 말고도 약수가 있다.',
                  chk=lambda: is_prime(p) and not any(is_prime(w) for w in ws))

@qtype(f'{U}-t03', '범위 안 소수의 개수', 's1', S1, '기본', small=True)
def t03(v, rng):
    a, b = pick(v, rng, (10, 30), lambda r: (lambda a: (a, a + r.choice([15, 20, 25])))(r.choice([1, 5, 10, 20, 30, 40, 50, 60])))
    ps = [p for p in range(a, b + 1) if is_prime(p)]
    return number(f'{a} 이상 {b} 이하의 자연수 중에서 소수는 모두 몇 개인가?', len(ps), f'{", ".join(map(str, ps))} → {len(ps)}개',
                  chk=lambda: len(ps) == sum(1 for n in range(a, b + 1) if n > 1 and all(n % k for k in range(2, n))))

@qtype(f'{U}-t04', '합성수 모두 고르기', 's1', S1, '기본', miscon=['one-is-composite'])
def t04(v, rng):
    if v == 0: ns = [1, 9, 17, 21, 29]
    else: ns = sorted([1] + rng.sample([p for p in PRIMES if p > 10], 2) + rng.sample([9, 15, 21, 25, 27, 33, 35] + TRICKY, 2))
    comp = [n for n in ns if n > 1 and not is_prime(n)]
    return multi('다음 중 합성수를 모두 고르면?', [(n, n in comp) for n in ns], f'1은 소수도 합성수도 아니다. 합성수: {", ".join(map(str, comp))}',
                 chk=lambda: all(ndiv(n) >= 3 for n in comp) and all(ndiv(n) <= 2 for n in ns if n not in comp))

STATE = [('1은 소수이다.', False, '소수는 약수가 2개인 수이다. 1은 약수가 1개뿐이다.'),
         ('2는 소수 중에서 하나뿐인 짝수이다.', True, '2보다 큰 짝수는 모두 2로 나누어지므로 합성수이다.'),
         ('모든 소수는 홀수이다.', False, '2는 짝수이면서 소수이다.'),
         ('합성수는 약수가 3개 이상인 수이다.', True, '합성수는 1과 자기 자신 말고도 약수가 있다.'),
         ('9는 홀수이므로 소수이다.', False, '9 = 3 × 3 이므로 합성수이다. 홀수라고 모두 소수는 아니다.'),
         ('가장 작은 합성수는 4이다.', True, '2와 3은 소수이고, 4 = 2 × 2 이다.'),
         ('자연수는 소수와 합성수로만 이루어져 있다.', False, '1은 소수도 합성수도 아니다.')]
@qtype(f'{U}-t05', '소수 · 합성수의 뜻 O/X', 's1', S1, '기초', miscon=['one-is-prime', 'odd-is-prime'], small=True)
def t05(v, rng):
    q, t, sol = STATE[v]
    return ox(q, t, sol)

# ── s2 거듭제곱 ──
POW = [(a, n) for a in (2, 3, 4, 5, 6, 10) for n in range(2, 8) if a ** n <= 1000]
@qtype(f'{U}-t06', '거듭제곱의 값', 's2', S1, '기초', miscon=['pow-as-mul'])
def t06(v, rng):
    a, n = pick(v, rng, (2, 5), lambda r: r.choice(POW))
    assert a * n != a ** n          # 2² = 2 × 2 처럼 곱과 같아지는 수는 뺌(오개념이 드러나지 않음)
    return number(f'{a}{sup(n)} 의 값은?', a ** n, f'{J(a, "을를")} {n}번 곱한다. {" × ".join([str(a)] * n)} = {a ** n} ({a} × {J(n, "이가")} 아니다)',
                  chk=lambda: val({a: n}) == a ** n and a * n != a ** n)

@qtype(f'{U}-t07', '곱을 거듭제곱으로 나타내기', 's2', S1, '기초', miscon=['base-exp-swap'])
def t07(v, rng):
    a, p, b, q = pick(v, rng, (2, 3, 5, 2), lambda r: (lambda ab: (ab[0], ri(r, 2, 4), ab[1], ri(r, 2, 4)))(sorted(r.sample([2, 3, 5, 7], 2))))
    assert p != q and p != a and q != b
    prod = ' × '.join([str(a)] * p + [str(b)] * q)
    right = F({a: p, b: q}); ws = [f'{a}{sup(q)} × {b}{sup(p)}', f'{p}{sup(a)} × {q}{sup(b)}', f'{a * p} × {b * q}']
    assert all(val_s(w) != a ** p * b ** q for w in ws)      # 값이 같은 보기(3² × 2³ 꼴)가 있으면 답이 둘이 됨 → 다시 뽑기
    return choice(rng, f'{J(prod, "을를")} 거듭제곱을 써서 나타내면?', right, ws, f'{J(a, "이가")} {p}번, {J(b, "이가")} {q}번 곱해졌다 → {right}',
                  chk=lambda: val({a: p, b: q}) == a ** p * b ** q)

@qtype(f'{U}-t08', '밑과 지수', 's2', S1, '기초', miscon=['base-exp-swap'])
def t08(v, rng):
    a, n = pick(v, rng, (7, 3), lambda r: (r.choice([2, 3, 5, 7, 10, 11]), ri(r, 2, 9)))
    assert a != n
    return blanks(f'{a}{sup(n)} 에서 밑은 □, 지수는 □ 이다.', [a, n], f'곱하는 수 {J(a, "이가")} 밑, 곱한 횟수 {J(n, "이가")} 지수이다.', chk=True)

@qtype(f'{U}-t09', '지수 찾기', 's2', S1, '기본', small=True)
def t09(v, rng):
    a, n = pick(v, rng, (3, 4), lambda r: r.choice([x for x in POW if x[0] in (2, 3, 5)]))
    return number(f'{J(a ** n, "은는")} {J(a, "을를")} 몇 번 곱한 수인가?', n, f'{" × ".join([str(a)] * n)} = {a ** n} → {n}번 곱했다({a ** n} = {a}{sup(n)}).',
                  chk=lambda: a ** n == val({a: n}))

# ── s3 소인수분해 ──
NS = [12, 18, 20, 24, 28, 36, 40, 45, 48, 50, 54, 56, 60, 63, 72, 75, 84, 90, 96, 98, 100, 108, 120, 126, 132, 140, 150, 180]
def wrong_fac(n):
    """소인수분해 오답 보기: 소수가 아닌 수가 섞임 · 지수 틀림 · 지수 빠짐"""
    d = fac(n); ps = sorted(d); p0 = next(p for p in ps if d[p] >= 2)
    rest = {p: e for p, e in d.items() if p != p0}
    w1 = ' × '.join([str(p0 * p0)] + ([f'{p0}{sup(d[p0] - 2) if d[p0] - 2 > 1 else ""}'] if d[p0] > 2 else []) + ([F(rest)] if rest else []))
    w2 = F({**d, p0: d[p0] + 1}); w3 = F({p: 1 for p in d})
    w4 = F({p: e for p, e in d.items() if p not in ps[-2:]}).replace('1', '') if len(ps) >= 3 else F({**d, ps[-1]: d[ps[-1]] + 1})
    if len(ps) >= 3: w4 = (w4 + ' × ' if w4 else '') + str(ps[-2] ** d[ps[-2]] * ps[-1] ** d[ps[-1]])
    return [w1, w2, w3, w4]
@qtype(f'{U}-t10', '소인수분해 하기', 's3', S1, '기본', miscon=['nonprime-factor'])
def t10(v, rng):
    n = pick(v, rng, 60, lambda r: r.choice(NS))
    return choice(rng, f'{J(n, "을를")} 소인수분해 한 것은?', F(fac(n)), wrong_fac(n), f'소수로만 나눈다. {n} = {F(fac(n))} (4, 6, 9 같은 합성수가 남으면 안 된다)',
                  chk=lambda: val(fac(n)) == n and all(is_prime(p) for p in fac(n)))

@qtype(f'{U}-t11', '소인수 모두 고르기', 's3', S1, '기본', miscon=['one-is-prime', 'nonprime-factor'])
def t11(v, rng):
    n = pick(v, rng, 60, lambda r: r.choice([x for x in NS if len(fac(x)) >= 2]))
    ps = sorted(fac(n)); comp = min(k for k in range(4, n) if n % k == 0 and not is_prime(k)); out = min(p for p in PRIMES if n % p)
    ns = sorted(set([1] + ps + [comp, out]))[:6]
    return multi(f'다음 중 {n}의 소인수를 모두 고르면?', [(k, k in ps) for k in ns], f'{n} = {F(fac(n))} → 소인수는 {", ".join(map(str, ps))} ({J(comp, "은는")} 약수이지만 소수가 아니다)',
                 chk=lambda: all(n % p == 0 and is_prime(p) for p in ps))

@qtype(f'{U}-t12', '지수의 합', 's3', S1, '기본', small=True)
def t12(v, rng):
    a, b = pick(v, rng, (3, 2), lambda r: (ri(r, 1, 5), ri(r, 1, 4)))
    n = 2 ** a * 3 ** b
    assert n <= 1000 and a != b
    return number(f'{J(n, "을를")} 소인수분해 하면 2ᵃ × 3ᵇ 이다. 자연수 a, b 에 대하여 a + b 의 값은?', a + b, f'{n} = {F(fac(n))} → a = {a}, b = {b} → a + b = {a + b}',
                  chk=lambda: fac(n) == {2: a, 3: b})

@qtype(f'{U}-t13', '소인수의 합', 's3', S1, '기본')
def t13(v, rng):
    n = pick(v, rng, 84, lambda r: r.choice([x for x in NS + [66, 70, 78, 110, 130, 154, 165, 170, 182, 195] if len(fac(x)) >= 2]))
    ps = sorted(fac(n))
    return number(f'{n}의 모든 소인수의 합은?', sum(ps), f'{n} = {F(fac(n))} → 소인수는 {", ".join(map(str, ps))} → 합 {sum(ps)}',
                  chk=lambda: sum(p for p in range(2, n + 1) if n % p == 0 and is_prime(p)) == sum(ps))

# 산(소레이드 묶음 c1): 제곱수 만들기 — 세 단계가 판마다 같은 수를 씀
def sq_n(v, rng):
    if v == 0: return 60
    while True:
        d = {p: rng.choice([1, 1, 2, 2, 3]) for p in rng.sample([2, 3, 5, 7], rng.choice([2, 2, 3]))}
        if 20 <= val(d) <= 600 and any(e % 2 for e in d.values()) and any(e % 2 == 0 for e in d.values()): return val(d)
SQ = lambda n: f'{n}에 가장 작은 자연수를 곱하여 어떤 자연수의 제곱이 되게 하려고 한다.'
@qtype(f'{U}-c1-1', '제곱수 만들기 ① 소인수분해', 's3', S1, '산', chain=(f'{U}-c1', 1, 3), miscon=['nonprime-factor'])
def c1a(v, rng):
    n = sq_n(v, rng)
    return choice(rng, f'{SQ(n)} 먼저 {J(n, "을를")} 소인수분해 한 것은?', F(fac(n)), wrong_fac(n), f'소수로만 나눈다. {n} = {F(fac(n))}', chk=lambda: val(fac(n)) == n)
@qtype(f'{U}-c1-2', '제곱수 만들기 ② 지수가 홀수인 소인수', 's3', S1, '산', chain=(f'{U}-c1', 2, 3))
def c1b(v, rng):
    n = sq_n(v, rng); d = fac(n); odd = [p for p in sorted(d) if d[p] % 2]
    return multi(f'{SQ(n)} {n} = {F(d)} 에서 지수가 홀수인 소인수를 모두 고르면? (지수가 안 보이면 1이다)', [(p, p in odd) for p in sorted(d)],
                 f'제곱수는 모든 지수가 짝수이다. 지수가 홀수인 소인수: {", ".join(map(str, odd))}', chk=lambda: all(d[p] % 2 for p in odd))
@qtype(f'{U}-c1-3', '제곱수 만들기 ③ 곱할 수', 's3', S1, '산', chain=(f'{U}-c1', 3, 3), miscon=['square-all-factors'])
def c1c(v, rng):
    n = sq_n(v, rng); d = fac(n); k = val({p: 1 for p in d if d[p] % 2})
    return number(f'{SQ(n)} {n} = {F(d)} 이다. 곱해야 하는 가장 작은 자연수는?', k, f'지수가 홀수인 소인수를 한 번씩 곱한다 → {k}. {n} × {k} = {n * k} = {int((n * k) ** 0.5)}²',
                  chk=lambda: int((n * k) ** 0.5) ** 2 == n * k and all(int((n * j) ** 0.5) ** 2 != n * j for j in range(1, k)))

# ── s4 약수 ──
@qtype(f'{U}-t15', '약수의 개수(소인수분해 꼴)', 's4', S1, '기본', miscon=['divcount-mul-exp'])
def t15(v, rng):
    p, a, q, b = pick(v, rng, (2, 3, 5, 2), lambda r: (lambda pq: (pq[0], ri(r, 1, 5), pq[1], ri(r, 1, 4)))(sorted(r.sample([2, 3, 5, 7], 2))))
    d = {p: a, q: b}
    assert val(d) <= 5000           # 중 1 수준 · 독립 검산기가 약수를 전부 세어 볼 수 있는 크기
    return number(f'{F(d)} 의 약수는 모두 몇 개인가?', (a + 1) * (b + 1), f'지수에 1씩 더해 곱한다. ({a} + 1) × ({b} + 1) = {(a + 1) * (b + 1)} ({a} × {J(b, "이가")} 아니다)',
                  chk=lambda: sum(1 for k in range(1, val(d) + 1) if val(d) % k == 0) == (a + 1) * (b + 1))

@qtype(f'{U}-t16', '약수의 개수(자연수)', 's4', S1, '기본', miscon=['divcount-mul-exp'])
def t16(v, rng):
    n = pick(v, rng, 72, lambda r: r.choice(NS + [16, 27, 32, 64, 81, 200, 225, 240, 360]))
    d = fac(n); k = ndiv(n)
    return number(f'{n}의 약수는 모두 몇 개인가?', k, f'{n} = {F(d)} → ' + ' × '.join(f'({e} + 1)' for _, e in sorted(d.items())) + f' = {k}',
                  chk=lambda: sum(1 for j in range(1, n + 1) if n % j == 0) == k)

@qtype(f'{U}-t17', '약수 모두 고르기(소인수분해 꼴)', 's4', S1, '기본')
def t17(v, rng):
    p, a, q, b, r_ = pick(v, rng, (2, 2, 3, 2, 5), lambda r: (lambda s: (s[0], ri(r, 2, 3), s[1], ri(r, 1, 3), s[2]))(r.sample([2, 3, 5, 7], 3)))
    if p > q: p, a, q, b = q, b, p, a
    assert a >= 1 and b >= 1
    N = {p: a, q: b}
    opts = [({p: 1, q: 1}, True), ({p: a + 1}, False), ({q: b}, True), ({p: a, r_: 1}, False), ({p: a, q: max(b - 1, 0)}, True)]
    opts = [(F(d), t) for d, t in opts]
    return multi(f'다음 중 {F(N)} 의 약수를 모두 고르면?', opts, f'약수는 {p}의 지수가 {a} 이하, {q}의 지수가 {b} 이하이고 다른 소인수가 없는 수이다.',
                 chk=lambda: all((val(N) % val_s(s) == 0) == t for s, t in opts))
def val_s(s):
    """'2² × 3' → 12 (보기 글자를 다시 수로)"""
    r = 1
    for part in s.split(' × '):
        m = re.match(r'(\d+)([⁰¹²³⁴⁵⁶⁷⁸⁹]*)$', part); e = int(m.group(2).translate(str.maketrans('⁰¹²³⁴⁵⁶⁷⁸⁹', '0123456789')) or 1)
        r *= int(m.group(1)) ** e
    return r

# ── s5 최대공약수 ──
def two(rng, lo=8, hi=96):
    while True:
        g = rng.choice([2, 3, 4, 5, 6, 8, 9, 10, 12]); a, b = sorted(rng.sample(range(2, 10), 2))
        if gcd(a, b) == 1 and lo <= g * a and g * b <= hi and a > 1: return g * a, g * b
@qtype(f'{U}-t18', '두 수의 최대공약수', 's5', S2, '기초', miscon=['gcd-lcm-swap'])
def t18(v, rng):
    a, b = pick(v, rng, (24, 36), two); g = gcd(a, b)
    return number(f'{J(a, "과와")} {b}의 최대공약수는?', g, f'{a} = {F(fac(a))}, {b} = {F(fac(b))} → 공통인 소인수의 작은 지수: {g}',
                  chk=lambda: g == max(k for k in range(1, a + 1) if a % k == 0 and b % k == 0))

def two_f(v, rng):
    if v == 0: return {2: 3, 3: 1, 5: 1}, {2: 2, 3: 2}
    while True:
        A = {p: ri(rng, 1, 3) for p in rng.sample([2, 3, 5, 7], 3)}; B = {p: ri(rng, 1, 3) for p in rng.sample([2, 3, 5, 7], rng.choice([2, 3]))}
        com = set(A) & set(B)
        if len(com) >= 2 and A != B and any(A[p] != B[p] for p in com) and set(A) != set(B): return A, B
def gl(A, B):
    G = {p: min(A[p], B[p]) for p in set(A) & set(B)}; L = {p: max(A.get(p, 0), B.get(p, 0)) for p in set(A) | set(B)}
    return G, L
@qtype(f'{U}-t19', '최대공약수(소인수분해 꼴)', 's5', S2, '기본', miscon=['gcd-lcm-swap', 'gcd-big-exp'])
def t19(v, rng):
    A, B = two_f(v, rng); G, L = gl(A, B)
    ws = [F(L), F({p: max(A[p], B[p]) for p in G}), F({p: min(A.get(p, 9), B.get(p, 9)) for p in L}), F({p: 1 for p in G})]
    return choice(rng, f'두 수 {F(A)}, {F(B)} 의 최대공약수는?', F(G), ws, '공통인 소인수만 고르고, 지수는 작은 쪽을 쓴다.',
                  chk=lambda: val(G) == gcd(val(A), val(B)))

@qtype(f'{U}-t20', '서로소 O/X', 's5', S2, '기초', miscon=['coprime-needs-prime'], small=True)
def t20(v, rng):
    truth = v % 2 == 0
    if v == 0: a, b = 8, 15
    else:
        while True:
            a, b = sorted(rng.sample([4, 6, 8, 9, 10, 14, 15, 21, 25, 27, 33, 35, 49], 2))
            if (gcd(a, b) == 1) == truth: break
    g = gcd(a, b)
    return ox(f'{J(a, "과와")} {J(b, "은는")} 서로소이다.', truth, f'최대공약수가 1이므로 서로소이다(둘 다 소수가 아니어도 된다).' if truth else f'최대공약수가 {g}이므로 서로소가 아니다.',
              chk=lambda: (g == 1) == truth)

THINGS = [('공책', '권', '연필', '자루'), ('사탕', '개', '초콜릿', '개'), ('귤', '개', '사과', '개'), ('볼펜', '자루', '지우개', '개'), ('빵', '개', '우유', '개')]
@qtype(f'{U}-t21', '최대공약수의 활용(똑같이 나누기)', 's5', S2, '기본', miscon=['gcd-lcm-swap'])
def t21(v, rng):
    (x, ux, y, uy), (a, b) = pick(v, rng, (THINGS[0], (48, 72)), lambda r: (r.choice(THINGS), two(r, 12, 96)))
    g = gcd(a, b)
    return number(f'{x} {a}{J(ux, "과와")} {y} {b}{J(uy, "을를")} 되도록 많은 학생에게 남김없이 똑같이 나누어 주려고 한다. 나누어 줄 수 있는 학생은 최대 몇 명인가?', g,
                  f'학생 수는 {J(a, "과와")} {b}의 공약수 → 가장 큰 것은 최대공약수 {g}',
                  chk=lambda: g == max(k for k in range(1, a + 1) if a % k == 0 and b % k == 0))

# ── s6 최소공배수 ──
@qtype(f'{U}-t22', '두 수의 최소공배수', 's6', S2, '기초', miscon=['gcd-lcm-swap', 'lcm-is-product'])
def t22(v, rng):
    a, b = pick(v, rng, (12, 18), lambda r: two(r, 6, 48)); l = lcm(a, b)
    return number(f'{J(a, "과와")} {b}의 최소공배수는?', l, f'{a} = {F(fac(a))}, {b} = {F(fac(b))} → 모든 소인수의 큰 지수: {l}',
                  chk=lambda: l == min(k for k in range(1, a * b + 1) if k % a == 0 and k % b == 0))

@qtype(f'{U}-t23', '최소공배수(소인수분해 꼴)', 's6', S2, '기본', miscon=['gcd-lcm-swap', 'lcm-small-exp'])
def t23(v, rng):
    A, B = two_f(v + 7 if v else 0, rng); G, L = gl(A, B)
    ws = [F(G), F({p: max(A[p], B[p]) for p in G}), F({p: min(A.get(p, 9), B.get(p, 9)) for p in L}), F({p: A.get(p, 0) + B.get(p, 0) for p in L})]
    return choice(rng, f'두 수 {F(A)}, {F(B)} 의 최소공배수는?', F(L), ws, '나온 소인수를 모두 쓰고, 지수는 큰 쪽을 쓴다.',
                  chk=lambda: val(L) == lcm(val(A), val(B)))

@qtype(f'{U}-t24', '최소공배수의 활용(동시에 출발)', 's6', S2, '기본', miscon=['gcd-lcm-swap'])
def t24(v, rng):
    a, b = pick(v, rng, (12, 20), lambda r: two(r, 6, 45)); l = lcm(a, b)
    return number(f'어느 정류장에서 A 버스는 {a}분마다, B 버스는 {b}분마다 출발한다. 두 버스가 동시에 출발한 뒤, 처음으로 다시 동시에 출발하는 것은 몇 분 후인가?', l,
                  f'{a}의 배수이면서 {b}의 배수인 가장 작은 수 → 최소공배수 {l}',
                  chk=lambda: l == min(k for k in range(1, a * b + 1) if k % a == 0 and k % b == 0))

@qtype(f'{U}-t25', '최대공약수 × 최소공배수 = 두 수의 곱', 's6', S2, '산')
def t25(v, rng):
    a, b = pick(v, rng, (18, 24), lambda r: two(r, 8, 90)); g, l = gcd(a, b), lcm(a, b)
    assert a != g and b != g
    return number(f'두 자연수의 최대공약수가 {g}, 최소공배수가 {l}이다. 한 수가 {a}일 때, 다른 한 수는?', b,
                  f'(두 수의 곱) = (최대공약수) × (최소공배수) → {g} × {l} ÷ {a} = {b}', chk=lambda: g * l == a * b)

# 산(소레이드 묶음 c2): 타일로 가장 작은 정사각형
def tile(v, rng): return (12, 18) if v == 0 else two(rng, 6, 40)
TI = lambda a, b: f'가로 {a} cm, 세로 {b} cm 인 직사각형 타일을 같은 방향으로 빈틈없이 붙여 가장 작은 정사각형을 만들려고 한다.'
@qtype(f'{U}-c2-1', '타일 정사각형 ① 무엇을 구하나', 's6', S2, '산', chain=(f'{U}-c2', 1, 3), miscon=['gcd-lcm-swap'], fig='help', small=True)
def c2a(v, rng):
    a, b = tile(v, rng)
    return choice(rng, f'{TI(a, b)} 정사각형의 한 변의 길이는 {J(a, "과와")} {b}의 무엇인가?', '최소공배수', ['최대공약수', '두 수의 곱', '두 수의 합'],
                  f'한 변은 {a}의 배수이면서 {b}의 배수이고, 가장 작아야 한다 → 최소공배수', keep=True, chk=True)
@qtype(f'{U}-c2-2', '타일 정사각형 ② 한 변의 길이', 's6', S2, '산', chain=(f'{U}-c2', 2, 3), fig='help')
def c2b(v, rng):
    a, b = tile(v, rng); l = lcm(a, b)
    return number(f'{TI(a, b)} 정사각형의 한 변의 길이는 몇 cm 인가?', l, f'{J(a, "과와")} {b}의 최소공배수 → {l} cm',
                  chk=lambda: l == min(k for k in range(1, a * b + 1) if k % a == 0 and k % b == 0))
@qtype(f'{U}-c2-3', '타일 정사각형 ③ 타일의 수', 's6', S2, '산', chain=(f'{U}-c2', 3, 3), fig='help')
def c2c(v, rng):
    a, b = tile(v, rng); l = lcm(a, b); k = (l // a) * (l // b)
    return number(f'{TI(a, b)} 정사각형의 한 변은 {l} cm 이다. 타일은 모두 몇 장 필요한가?', k, f'가로로 {l} ÷ {a} = {l // a}장, 세로로 {l} ÷ {b} = {l // b}장 → {l // a} × {l // b} = {k}장',
                  chk=lambda: k * a * b == l * l)

if __name__ == '__main__': write_unit(U)
