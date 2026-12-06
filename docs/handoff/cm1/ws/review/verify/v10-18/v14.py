from common import *
def rts(q):
    r = list(solve(lhs_eq(q).subs(x, XC), XC)); r = r * 2 if len(r) == 1 else r; return r
def S(key, q, it):
    A = ans(it)
    r = rts(q) if '이차방정식' in q and 'k = 0' not in q else None
    if key == 'm1-1': return simplify(r[0] + r[1]), num(A)
    if key == 'm1-2': return simplify(r[0] * r[1]), num(A)
    ex = {'m2-1': al**2 + be**2, 'm2-2': 1/al + 1/be, 'm3-1': (al + 1)*(be + 1), 'm3-2': be/al + al/be, 'm5-1': al**3 + be**3}
    if key in ex: return nsimplify(simplify(ex[key].subs({al: r[0], be: r[1]}))), num(A)
    if key.startswith('m4'):
        f = lhs_eq(q); m = int(rx.search(r'다른 근의 (\d)배', q).group(1)); t = Symbol('t')
        sols = solve([f.subs(x, t), f.subs(x, m*t)], [t, k], dict=True); sols = [s_ for s_ in sols if s_[t] != 0]
        assert len(sols) == 1
        if key == 'm4-1': return f'α, {m}α', A
        if key == 'm4-2': return sols[0][t], num(A)
        if key == 'm4-3': return sols[0][k], num(A)
run(14, S, {'b-1': 'm1-1', 'b-2': 'm1-2', 'b-3': 'm2-1', 'b-4': 'm3-1'})
