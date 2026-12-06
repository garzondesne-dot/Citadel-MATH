from common import *
def fl(q):
    f = E(rx.search(r'이차함수 y = (.+?) 의 그래프', q).group(1)); g = E(rx.search(r'직선 y = (.+?) [이가의] ', q).group(1)); return expand(f), expand(g)
def S(key, q, it):
    A = ans(it); f, g = fl(q); h = expand(f - g)
    if key == 'm1-1': return sorted(set(solve(h, x))), sorted(E(t) for t in A.split(', '))
    if key == 'm2-1': L, R = A.split(' = '); return h, expand(E(L) - E(R))
    if key in ('m2-2', 'm2-3'): return POS(disc(h)), A
    if key == 'm3-1': return ineq_text(disc(h) < 0, a), A
    if key in ('m3-2', 'm5-1'): return solve(disc(h), a), [num(A)]
    if key == 'm4-1': L, R = A.split(' = '); return h, expand(E(L) - E(R))
    if key == 'm4-2': L, R = A.split(' = '); return disc(h), expand(E(L) - E(R))
    if key == 'm4-3': return sorted(solve(disc(h), a)), sorted(E(t) for t in A.split(', '))
run(17, S, {'b-1': 'm1-1', 'b-2': 'm2-2', 'b-3': 'm3-1', 'b-4': 'm3-2'})
