from common import *
def eqsol(q):
    m = rx.search(r'등식 (.+?) [을를] 만족', q); L, R = m.group(1).split(' = ')
    d = expand(E(L) - E(R)); return solve([re(d), im(d)], [x, y], dict=True)[0]
def S(key, q, it):
    A = ans(it)
    if key == 'm1-1':
        m = rx.search(r'복소수 (.+?) 의 (실수부분|허수부분)', q); z = E(m.group(1))
        return (re(z) if m.group(2) == '실수부분' else im(z)), num(A)
    if key == 'm1-2':
        return sorted(c for c in it['ch'] if im(E(c)) != 0), sorted(A)
    if key in ('m2-1', 'm4-2'): return eqsol(q)[x], num(A)
    if key in ('m2-2', 'm4-3'): return eqsol(q)[y], num(A)
    if key == 'm3-1':
        z = E(rx.search(r'복소수 (.+?) 의 켤레', q).group(1)); return expand(conjugate(z)), E(A)
    if key == 'm3-2':
        z = E(rx.search(r'켤레복소수가 (.+?) 일 때', q).group(1)); w = conjugate(z); return re(w) + im(w), num(A)
    if key == 'm4-1':
        s = eqsol(q); good = sorted(c for c in it['ch'] if (lambda L, R: simplify(E(L).subs(s) - E(R)) == 0)(*c.split(' = ')))
        return good, sorted(A)
    if key == 'm5-1':
        K = E(rx.search(r'제곱하여 (\S+)', q).group(1)); return set(solve(Symbol('t')**2 - K)), eqset(A)
run(10, S, {'b-1': 'm1-1', 'b-2': 'm2-1', 'b-3': 'm3-1', 'b-4': 'm4-2'})
