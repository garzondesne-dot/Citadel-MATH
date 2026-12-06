from common import *
cz = lambda s: expand(E(s))
def ab(q):
    m = rx.search(r'α = (.+?), β = (.+?) 에 대하여', q); return cz(m.group(1)), cz(m.group(2))
def S(key, q, it):
    A = ans(it)
    if key in ('m1-1', 'm1-2', 'm2-1', 'm3-2'):
        e = rx.search(r'^(.+?) [을를] 계산하면', q).group(1); return expand(simplify(E(e))), cz(A)
    if key == 'm2-2':
        z = cz(rx.search(r'z = (.+?) 와 그', q).group(1)); return expand(z * conjugate(z)), num(A)
    if key == 'm3-1':
        d = rx.search(r'÷ \((.+?)\) [을를]', q).group(1); return expand(conjugate(cz(d))), cz(A)
    if key == 'm4-1':
        A1, B1 = symbols('A1 B1'); ex = A1*conjugate(A1) + conjugate(A1)*B1 + A1*conjugate(B1) + B1*conjugate(B1)
        al_, be_ = ab(q); ok = [c for c in it['ch'] if all(simplify(ex.subs({A1: u, B1: w}) - E(c.replace('α\u0305', 'conjugate(alpha)').replace('β\u0305', 'conjugate(beta)')).subs({al: u, be: w})) == 0 for u, w in [(al_, be_), (1 + 2*I, 3 - I), (2 - I, -1 + 4*I)])]
        return ok, [A]
    if key == 'm4-2':
        u, w = ab(q); s = expand(u + w); return [s, expand(conjugate(s))], [cz(t) for t in A.split(', ')]
    if key == 'm4-3':
        u, w = ab(q); return expand(u*conjugate(u) + conjugate(u)*w + u*conjugate(w) + w*conjugate(w)), num(A)
    if key == 'm5-1':
        e = rx.search(r'이용하여 (.+?) 의 값', q).group(1); return expand(E(e)), cz(A)
run(11, S, {'b-1': 'm1-2', 'b-2': 'm2-1', 'b-3': 'm2-2', 'b-4': 'm3-2'})
