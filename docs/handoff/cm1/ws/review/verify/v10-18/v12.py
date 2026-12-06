from common import *
def S(key, q, it):
    A = ans(it)
    if key in ('m1-1', 'm2-1', 'm2-2', 'm3-1', 'm3-2'):
        e = rx.search(r'^(.+?) (?:[을를] (?:허수단위|계산)|의 값)', q).group(1); return expand(E(e)), expand(E(A))
    if key == 'm1-2':
        K = E(rx.search(r'^(\S+) 의 제곱근', q).group(1)); return set(solve(Symbol('t')**2 - K)), eqset(A)
    if key in ('m4-1',): return expand(sum(I**t for t in range(1, 5))), E(A)
    if key == 'm4-2':
        n = int(rx.search(r'항 (\d+)개', q).group(1)); return n % 4, int(A)
    if key == 'm4-3':
        n = int(rx.search(r'i([⁰¹²³⁴⁵⁶⁷⁸⁹]+) 의 값은', q).group(1).translate(SUPM)); return expand(sum(I**t for t in range(1, n + 1))), expand(E(A))
    if key == 'm5-1':
        K = int(rx.search(r'x² \+ (\d+) = 0', q).group(1)); return set(solve(Symbol('t')**2 + K)), eqset(A)
run(12, S, {'b-1': 'm1-1', 'b-2': 'm2-1', 'b-3': 'm3-1', 'b-4': 'm4-3'})
