from common import *
def S(key, q, it):
    A = ans(it)
    if key == 'm1-1': return croots(lhs_eq(q)), eqset(A)
    if key == 'm1-2': return ('O' if disc(lhs_eq(q)) < 0 else 'X'), A
    if key == 'm2-1': return disc(lhs_eq(q)), num(A)
    if key in ('m2-2', 'm5-1'): return KIND(disc(lhs_eq(q))), A
    if key == 'm3-1': return ineq_text(disc(lhs_eq(q)) >= 0, a), A
    if key == 'm3-2': return solve(disc(lhs_eq(q)), a), [num(A)]
    if key == 'm4-1': return 'D = 0', A
    if key == 'm4-2': return disc(lhs_eq(q)), E(A)
    if key == 'm4-3': return solve(disc(lhs_eq(q)), k), [num(A)]
run(13, S, {'b-1': 'm1-1', 'b-2': 'm2-2', 'b-3': 'm3-1', 'b-4': 'm4-3'})
