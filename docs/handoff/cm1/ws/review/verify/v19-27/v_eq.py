import sys, re, itertools, math
sys.path.insert(0, __import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from vlib import *
import numpy as np
from fractions import Fraction as Fr

def coeffs(expr, var='x', deg=4):
    """다항식 글자 → 계수(높은 차수부터) · 점 대입 + 연립(정수 계수 가정)"""
    xs = list(range(-2, deg - 1)) if False else [Fr(t) for t in range(-2, deg - 1)]
    xs = [Fr(t) for t in range(0, deg + 1)]
    A = [[x ** (deg - j) for j in range(deg + 1)] for x in xs]; b = [Fr(E(expr, **{var: x})) for x in xs]
    # 가우스 소거 (분수)
    n = deg + 1; M = [row[:] + [b[i]] for i, row in enumerate(A)]
    for c in range(n):
        p = next(r for r in range(c, n) if M[r][c] != 0); M[c], M[p] = M[p], M[c]
        for r in range(n):
            if r != c and M[r][c] != 0:
                f = M[r][c] / M[c][c]; M[r] = [a - f * bb for a, bb in zip(M[r], M[c])]
    return [M[i][n] / M[i][i] for i in range(n)]

def real_roots(cs):
    cs = [float(c) for c in cs]
    while cs and abs(cs[0]) < 1e-12: cs.pop(0)
    rs = np.roots(cs); out = sorted({round(r.real, 6) for r in rs if abs(r.imag) < 1e-7})
    return out

def solset(ch, var='x'):
    """'x = 1 또는 x = −2' → {1, −2}"""
    return sorted(float(E(t.split('=')[1])) for t in ch.split('또는'))

def lhs(q, kw='방정식'):
    return re.search(kw + r' (.+?) = 0', q).group(1)

def check19():
    P = load(19); r = R(19)
    for key, v, it in items(P):
        q = it['q']
        if '울타리' in q:
            L = int(re.search(r'길이가 (\d+) m 인', q).group(1))
            if '세로의 길이' in q: r.choices_unique(key, v, it, lambda c: same_expr(c, f'{L} − x'))
            elif '식으로' in q: r.choices_unique(key, v, it, lambda c: same_expr(c.split('=')[1], f'x*({L}-x)'))
            else:
                val = max(Fr(t, 4) * (L - Fr(t, 4)) for t in range(0, 4 * L + 1)); r.ok(key, v, it, val, val == int(it['a']))
        elif '쏘아 올린' in q:
            f = re.search(r'y = (.+?) \(m\)', q).group(1); cs = coeffs(f, 't', 2); tv = -cs[1] / (2 * cs[0]); top = E(f, t=tv)
            # 격자 확인(꼭짓점이 최대)
            assert all(E(f, t=Fr(t, 10)) <= top for t in range(0, 200))
            val = tv if '몇 초 후' in q else top
            r.ok(key, v, it, val, val == int(it['a']))
        elif '빵' in q:
            a = int(re.search(r'한 개에 (\d+) 원', q).group(1)); b = int(re.search(r'하루에 (\d+) 개', q).group(1))
            rev = lambda x: (a + 100 * x) * (b - 10 * x)
            if '식으로' in q: r.choices_unique(key, v, it, lambda c: all(abs(E(c.split('=')[1], x=x) - rev(x)) < 1e-9 for x in (0, 1, 2, 5, Fr(7, 2))))
            else:
                val = max(range(0, b // 10 + 1), key=rev); assert rev(val) > rev(val - 1) and rev(val) > rev(val + 1)
                r.ok(key, v, it, val, val == int(it['a']))
        elif '직각삼각형' in q:
            a, b = [int(t) for t in re.search(r'두 변의 길이가 (\d+), (\d+) 인', q).groups()]
            other = lambda x: b * (1 - Fr(x) / a)            # 닮음 (빗변 위의 점)
            if '변의 길이는?' in q: r.choices_unique(key, v, it, lambda c: all(E(c, x=x) == other(x) for x in (0, 1, Fr(1, 2), 3)))
            elif '식으로' in q: r.choices_unique(key, v, it, lambda c: all(E(c.split('=')[1], x=x) == x * other(x) for x in (0, 1, Fr(1, 2), 3)))
            else:
                val = max(Fr(t, 100) * other(Fr(t, 100)) for t in range(0, 100 * a + 1)); r.ok(key, v, it, val, val == int(it['a']))
        elif '농도' in q:
            f = re.search(r'y = (.+?) 이다', q).group(1); lo, hi = [int(t) for t in re.search(r'(\d+) ≤ t ≤ (\d+)', q).groups()]
            val = min(E(f, t=Fr(t, 10)) for t in range(10 * lo, 10 * hi + 1)); r.ok(key, v, it, val, val == int(it['a']))
        else: r.skip.append((key, v, q[:60]))
    r.report(); return r

def check2021(n):
    P = load(n); r = R(n)
    for key, v, it in items(P):
        q = it['q']
        try:
            if 'ω' in q:
                W = complex(-0.5, math.sqrt(3) / 2)
                if '의 값은?' in q and '+' not in q.split('할 때,')[1]:
                    e = int(''.join(SUPD[c] for c in re.search(r'ω([⁰¹²³⁴⁵⁶⁷⁸⁹]+) 의 값', q).group(1))); val = W ** e
                    r.ok(key, v, it, val, abs(val - int(it['a'])) < 1e-9)
                elif '값을 구하면' in q:
                    ex = re.search(r'이용하여 (.+?) 의 값을', q).group(1); val = E(ex.replace('ω', 'w'), w=W) if False else eval(py(ex), {'__builtins__': {}}, {'W': W})
                    r.ok(key, v, it, val, abs(val - int(it['a'])) < 1e-9)
                else:
                    ex = re.search(r'할 때, (.+?) 의 값은', q).group(1); val = eval(py(ex), {'__builtins__': {}}, {'W': W})
                    r.choices_unique(key, v, it, lambda c: c != 'ω' and abs(E(c) - val) < 1e-9)
                continue
            if '수조' in q:
                V = int(re.search(r'수조에 (\d+)π', q).group(1)); g = int(re.search(r'위에서부터 (\d+) m', q).group(1))
                vol = lambda x: x * x * (x - g)          # π 뺌: 반지름 = 높이 = x, 물 높이 x − g
                if '부피를 x 로' in q: r.choices_unique(key, v, it, lambda c: all(abs(E(c, x=x) - math.pi * vol(x)) < 1e-9 for x in (4, 5, 7.5)))
                elif '방정식을 세워' in q: r.choices_unique(key, v, it, lambda c: all(E(lhs(c, '^'), x=x) if False else E(c.split('=')[0], x=x) == vol(x) - V for x in (0, 1, 3, 6)))
                else:
                    sol = [h for h in range(g + 1, 50) if vol(h) == V]; assert real_roots([1, -g, 0, -V]) == [float(sol[0])]
                    r.ok(key, v, it, sol, sol == [int(it['a'])])
                continue
            if '직육면체' in q:
                a, b = [int(t) for t in re.search(r'x, x \+ (\d+), x \+ (\d+) 인', q).groups()]; V = int(re.search(r'부피가 (\d+)', q).group(1))
                if '방정식을 세워' in q: r.choices_unique(key, v, it, lambda c: all(E(c.split('=')[0], x=x) == x * (x + a) * (x + b) - V for x in (0, 1, 2, 5)))
                else:
                    rr = [t for t in real_roots(coeffs(f'x*(x+{a})*(x+{b})-{V}', 'x', 3)) if t > 0]; r.ok(key, v, it, rr, rr == [float(it['a'])])
                continue
            if 'ax²' in q:                          # 한 근을 알 때 a
                f = lhs(q); k = E(re.search(r'한 근이 (\S+) 일 때', q).group(1))
                # f(k) = 0 → a 에 대한 일차식: a = −(나머지)/k²
                rest = E(f.replace('ax²', '0'), x=k); val = Fr(-rest, k * k); r.ok(key, v, it, val, val == int(it['a'])); continue
            if '나머지 두 근' in q:
                f = lhs(q); k = E(re.search(r'한 근이 (\S+) 일 때', q).group(1)); rs = real_roots(coeffs(f, 'x', 3)); assert abs(E(f, x=k)) < 1e-9
                rest = sorted(rs[:]); rest.remove(float(k)) if float(k) in rest else None
                r.choices_unique(key, v, it, lambda c: sorted(float(E(t)) for t in c.split(', ')) == rest); continue
            if '= X 로 놓으면 X 의 값은' in q or ('X 로 놓으면' in q and '해를 모두' in q):
                full = re.search(r'사차방정식 (.+?) = 0', q).group(1); core = re.search(r'에서 (.+?) = X 로', q).group(1)
                cx = coeffs(full, 'x', 4); rs = real_roots(cx)
                Xs = sorted({round(E(core, x=t), 6) for t in rs})
                if 'X 의 값은' in q: r.choices_unique(key, v, it, lambda c: solset(c.replace('X', 'x')) == Xs)
                else: r.choices_unique(key, v, it, lambda c: solset(c) == rs and len(rs) == 4)
                continue
            if 'x² = X 로 놓고' in q:
                f = lhs(q, '사차방정식'); cx = coeffs(f, 'x', 4)
                r.choices_unique(key, v, it, lambda c: all(E(c.split('=')[0], X=Xv) == cx[0] * Xv ** 2 + cx[2] * Xv + cx[4] for Xv in (0, 1, 3, -2))); continue
            if '인수분해 하면' in q or '첫 단계' in q:
                f = lhs(q); deg = 4 if '사차' in q else 3
                r.choices_unique(key, v, it, lambda c: all(abs(E(c.split('=')[0], x=x) - E(f, x=x)) < 1e-9 for x in (0, 1, -1, 2, 3, Fr(1, 2)))); continue
            if 'f(α) = 0 이 되는 α' in q:
                f = lhs(q, '사차방정식'); r.choices_unique(key, v, it, lambda c: E(f, x=E(c)) == 0); continue
            if '실근' in q or '해는?' in q or '해 중 실수' in q or '근과 가장 작은 근' in q:
                f = re.search(r'방정식 (.+?) = 0', q).group(1); deg = 4 if '사차' in q else 3
                rs = real_roots(coeffs(f, 'x', deg)); allr = [complex(z) for z in np.roots([float(c) for c in coeffs(f, 'x', deg)])]
                if '가장 큰 근과 가장 작은 근의 곱' in q: val = max(rs) * min(rs); r.ok(key, v, it, val, abs(val - int(it['a'])) < 1e-9); continue
                if it['type'] == 'number': r.ok(key, v, it, rs, rs == [float(it['a'])]); continue
                if '해는?' in q and '실근' not in q:
                    assert all(abs(z.imag) < 1e-7 for z in allr)          # 삼차의 해 = 실근 셋
                r.choices_unique(key, v, it, lambda c: c != '실수인 해가 없다' and solset(c) == rs); continue
            r.skip.append((key, v, q[:70]))
        except Exception as e:
            r.skip.append((key, v, q[:60], repr(e)[:90]))
    r.report(); return r

def check22():
    P = load(22); r = R(22)
    def pairs(c): return sorted((E(a.split('=')[1]), E(b.split('=')[1])) for a, b in (p.split(', ') for p in c.split(' 또는 ')))
    def solve(eqs):
        out = []
        for x in [Fr(t, 2) for t in range(-60, 61)]:
            for y in [Fr(t, 2) for t in range(-60, 61)]:
                if all(f(x, y) for f in eqs): out.append((x, y))
        return sorted(out)
    def eqf(s):
        a, b = s.split('='); ca = compile(py(a), 'a', 'eval'); cb = compile(py(b), 'b', 'eval')
        return lambda x, y: eval(ca, {'__builtins__': {}}, {'x': x, 'y': y}) == eval(cb, {'__builtins__': {}}, {'x': x, 'y': y})
    for key, v, it in items(P):
        q = it['q']
        try:
            if '직사각형' in q:
                per = int(re.search(r'둘레의 길이가 (\d+)', q).group(1)); c = int(re.search(r'대각선의 길이가 (\d+)', q).group(1))
                sol = [(x, y) for x in range(1, per) for y in range(1, per) if 2 * (x + y) == per and x * x + y * y == c * c and x > y]
                if '맞는 식을' in q: r.choices_unique(key, v, it, lambda ch: len(sol) == 1 and eqf(ch)(*sol[0]))
                elif 'xy 의 값' in q: r.ok(key, v, it, sol, sol[0][0] * sol[0][1] == int(it['a']))
                else: r.ok(key, v, it, sol, len(sol) == 1 and sol[0][0] == int(it['a']))
                continue
            sysm = re.search(r'연립방정식 (.+?) (?:에서|의 해)', q).group(1); eqs = [eqf(s) for s in sysm.split(', ')]
            S = solve(eqs)
            if 'x 의 값은?' in q: xs = sorted({x for x, y in S}); r.ok(key, v, it, xs, xs == [int(it['a'])]); continue
            if '대입하여 정리하면' in q:
                sub = re.search(r'에서 (y = .+?) 을 둘째', q).group(1).split('= ')[1]; sec = sysm.split(', ')[1]
                a, b = sec.split('=')
                g = lambda x: E(a, x=x, y=E(sub, x=x)) - E(b)
                r.choices_unique(key, v, it, lambda ch: all(E(ch.split('=')[0], x=x) == g(x) for x in (0, 1, -2, 3, Fr(1, 2)))); continue
            if '어떤 이차방정식의 두 근' in q:
                r.choices_unique(key, v, it, lambda ch: sorted(real_roots(coeffs(ch.split('=')[0], 't', 2))) == sorted({float(x) for x, y in S} | {float(y) for x, y in S}) and len(S) == 2); continue
            if '관계는?' in q:
                first = sysm.split(', ')[0]
                def rel(ch):
                    fs = []
                    for part in ch.split(' 또는 '):
                        a, b = part.split('='); fs.append(lambda x, y, a=a, b=b: E(a, x=x, y=y) == E(b, x=x, y=y))
                    return all((E(first.split('=')[0], x=x, y=y) == 0) == any(f(x, y) for f in fs) for x in range(-6, 7) for y in range(-6, 7))
                r.choices_unique(key, v, it, rel); continue
            if '인 경우의 해' in q:
                cond = re.search(r'에서 (x = \S+) 인 경우', q).group(1); m_ = E(cond.split('= ')[1].replace('y', ''))
                S2 = [(x, y) for x, y in S if x == m_ * y]
                r.choices_unique(key, v, it, lambda ch: pairs(ch) == S2); continue
            if '해를 모두' in q:
                r.choices_unique(key, v, it, lambda ch: pairs(ch) == S); continue
            r.skip.append((key, v, q[:60]))
        except Exception as e:
            r.skip.append((key, v, q[:60], repr(e)[:90]))
    r.report(); return r

def check27():
    from itertools import product
    P = load(27); r = R(27)
    for key, v, it in items(P):
        q = it['q']
        try:
            if '주사위 두 개' in q:
                a, b = [int(t) for t in re.search(r'합이 (\d+) 또는 (\d+) 인', q).groups()]
                val = sum(1 for x, y in product(range(1, 7), repeat=2) if x + y in (a, b)); r.ok(key, v, it, val, val == int(it['a']))
            elif '의 배수 또는' in q:
                n, a, b = [int(t) for t in re.search(r'1 부터 (\d+) 까지의 자연수 중에서 (\d+) 의 배수 또는 (\d+) 의 배수', q).groups()]
                val = sum(1 for t in range(1, n + 1) if t % a == 0 or t % b == 0); r.ok(key, v, it, val, val == int(it['a']))
            elif '상의' in q:
                nums = [int(t) for t in re.findall(r'(\d+)(?:벌|켤레)', q)]; val = math.prod(nums); r.ok(key, v, it, val, val == int(it['a']))
            elif '전개했을 때' in q:
                A, B = re.search(r'\((.+?)\)\((.+?)\)', q).groups(); val = len({(s, t) for s in A.split(' + ') for t in B.split(' + ')}); r.ok(key, v, it, val, val == int(it['a']))
            elif 'x + y ≤' in q:
                n = int(re.search(r'x \+ y ≤ (\d+)', q).group(1)); val = sum(1 for x in range(0, n + 1) for y in range(0, n + 1) if x + y <= n); r.ok(key, v, it, val, val == int(it['a']))
            elif 'x + 2y =' in q:
                n = int(re.search(r'x \+ 2y = (\d+)', q).group(1)); val = sum(1 for x in range(1, n + 1) for y in range(1, n + 1) if x + 2 * y == n); r.ok(key, v, it, val, val == int(it['a']))
            elif '주사위' in q:
                n = int(re.search(r'주사위 (\d+)개', q).group(1)); w = re.search(r'곱이 (.+?)인 경우', q).group(1); k = {'짝수': 2, '3 의 배수': 3, '5 의 배수': 5}[w]
                allc = list(product(range(1, 7), repeat=n))
                if '모든 경우의 수' in q: val = len(allc)
                elif '「아닌」' in q: val = sum(1 for t in allc if math.prod(t) % k)
                else: val = sum(1 for t in allc if math.prod(t) % k == 0)
                if it['type'] == 'choice': r.choices_unique(key, v, it, lambda c: int(c) == val)
                else: r.ok(key, v, it, val, val == int(it['a']))
            elif '동전' in q:
                a, b = [int(t) for t in re.search(r'동전 (\d+)개와 100 원짜리 동전 (\d+)개', q).groups()]
                val = sum(1 for i in range(a + 1) for j in range(b + 1) if i + j > 0); r.ok(key, v, it, val, val == int(it['a']))
            else: r.skip.append((key, v, q[:60]))
        except Exception as e:
            r.skip.append((key, v, q[:60], repr(e)[:90]))
    r.report(); return r

if __name__ == '__main__':
    for n in map(int, sys.argv[1:]):
        {19: check19, 22: check22, 27: check27}.get(n, lambda: check2021(n))()
