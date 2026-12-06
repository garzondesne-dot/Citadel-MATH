from common import *
def fy(q): return expand(E(rx.search(r'이차함수 y = (.+?) (?:의|[을를]) ', q).group(1)))
def rng_(q):
    m = rx.search(r'^(\S+) ≤ x ≤ (\S+) 일 때', q); return (E(m.group(1)), E(m.group(2))) if m else None
def ext(f, lo, hi):
    c = [lo, hi] + [r for r in solve(diff(f, x), x) if lo <= r <= hi]; vals = [f.subs(x, t) for t in c]; return max(vals), min(vals)
def S(key, q, it):
    A = ans(it); f = fy(q); R = rng_(q)
    if key == 'm1-1':
        L, Rr = A.split(' = '); return f, expand(E(Rr))
    if key == 'm1-2':
        c = solve(diff(f, x), x)[0]; v_ = f.subs(x, c); lc = Poly(f, x).LC()
        return (f'최솟값 {v_} (최댓값은 없다)' if lc > 0 else f'최댓값 {v_} (최솟값은 없다)').replace('-', '−'), A
    if key == 'm2-1':
        p_ = solve(diff(f, x), x)[0]; return ('포함된다' if R[0] <= p_ <= R[1] else '포함되지 않는다'), A
    if key in ('m2-2', 'm3-1'): return ext(f, *R)[0], num(A)
    if key in ('m2-3', 'm3-2', 'm5-1'): return ext(f, *R)[1], num(A)
    if key.startswith('m4'):
        M = E(rx.search(r'최댓값이 (\S+) 이다', q).group(1)); lo, hi = R
        # 아래로 볼록 → 최대는 양 끝 중 하나: 두 경우를 모두 풀어 맞는 k 를 고름
        ks = [s_ for t in (lo, hi) for s_ in solve(f.subs(x, t) - M, k) if ext(f.subs(k, s_), lo, hi)[0] == M]
        ks = sorted(set(ks)); assert len(ks) == 1; kk = ks[0]
        xs = [t for t in (lo, hi) if f.subs({k: kk, x: t}) == M]
        if key == 'm4-1': return xs, [E(A.replace('x = ', ''))]
        if key == 'm4-2': L, Rr = A.split(' = '); return simplify(f.subs(x, xs[0]) - M), expand(E(L) - E(Rr))
        if key == 'm4-3': return kk, num(A)
run(18, S, {'b-1': 'm1-2', 'b-2': 'm2-2', 'b-3': 'm2-3', 'b-4': 'm3-2'})
