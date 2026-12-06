from common import *
def fy(q): return expand(E(rx.search(r'y = (.+?) 의 그래프', q).group(1)))
def S(key, q, it):
    A = ans(it)
    if key in ('m1-1', 'm1-2'):
        r = sorted(set(solve(fy(q), x))); return r, sorted(E(t) for t in A.split(', '))
    if key.startswith('m2'): return POS(disc(fy(q))), A
    if key == 'm3-1': return ineq_text(disc(fy(q)) > 0, k), A
    if key == 'm3-2': return solve(disc(fy(q)), k), [num(A)]
    if key.startswith('m4'):
        f = fy(q); d = int(rx.search(r'거리가 (\d+) 이다', q).group(1))
        sol = [s_ for s_ in solve(disc(f) - d**2, a) if s_ > 0]; assert len(sol) == 1; av = sol[0]
        r = sorted(solve(f.subs(a, av), x)); assert r[1] - r[0] == d
        if key == 'm4-1':
            good = []
            for c in it['ch']:
                L, R = c.split(' = '); L = L.replace('|α − β|', 'Abs(α − β)')
                if simplify(E(L).subs({al: r[0], be: r[1]}) - E(R).subs(a, av)) == 0: good.append(c)
            return sorted(good), sorted(A)
        if key == 'm4-2': return expand((al - be)**2), expand(E(A))
        return av, num(A)
    if key == 'm5-1':
        m = rx.search(r'x좌표가 (\S+), (\S+) 일 때', q); r1, r2 = E(m.group(1)), E(m.group(2))
        P_ = Poly(expand((x - r1)*(x - r2)), x); return P_.coeff_monomial(x) + P_.coeff_monomial(1), num(A)
run(16, S, {'b-1': 'm1-1', 'b-2': 'm2-2', 'b-3': 'm3-1', 'b-4': 'm3-2'})
