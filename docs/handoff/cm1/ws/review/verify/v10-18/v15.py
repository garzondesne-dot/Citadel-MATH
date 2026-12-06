from common import *
def eqp(s): L, R = s.split(' = '); return expand(E(L) - E(R))
def S(key, q, it):
    A = ans(it)
    if key in ('m1-1', 'm1-2', 'm1-3', 'm5-1'):
        m = rx.search(r'두 수 (.+?), (.+?) [을를] 근으로 하고 x² 의 계수가 (\d+)', q); r1, r2, c = E(m.group(1)), E(m.group(2)), int(m.group(3))
        return expand(c*(x - r1)*(x - r2)), eqp(A)
    if key.startswith('m2'):
        r = list(solve(lhs_eq(q).subs(x, XC), XC)); r = r * 2 if len(r) == 1 else r; u, w = r
        n1, n2 = ((u + w, u*w) if key == 'm2-1' else (u + 1, w + 1))
        return expand(simplify(expand((x - n1)*(x - n2)))), eqp(A)
    if key.startswith('m3'):
        f = expand(E(rx.search(r'이차식 (.+?) [을를] 복소수', q).group(1)))
        return f, expand(E(A))
    if key.startswith('m4'):
        z = E(rx.search(r'한 근이 (.+?) 이다', q).group(1)); f = x**2 + a*x + b
        s_ = solve([re(expand(f.subs(x, z))), im(expand(f.subs(x, z)))], [a, b], dict=True)[0]
        if key == 'm4-1':
            r = [rr for rr in solve((f.subs(s_)).subs(x, XC), XC) if simplify(rr - z) != 0]; return simplify(r[0]), E(A)
        return (s_[a] if key == 'm4-2' else s_[b]), num(A)
run(15, S, {'b-1': 'm1-1', 'b-2': 'm1-3', 'b-3': 'm3-2', 'b-4': 'm4-1'})
