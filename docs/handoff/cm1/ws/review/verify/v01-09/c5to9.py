from ck import *
from c1to4 import div2, L4_q, L4_r
def ident(s):
    l, r = s.split(' = '); return sp.expand(S(l) - S(r)) == 0
def unk_identity(it):
    """등식 L = R 이 x에 대한 항등식 → 미지수 풀기"""
    q = it['q']; m = re.search(r'등식 (.+?) = (.+?) [이가] x에 대한 항등식', q)
    L, Rr = S(m.group(1)), S(m.group(2)); unk = sorted((L - Rr).free_symbols - {x}, key=str)
    eqs = sp.Poly(sp.expand(L - Rr), x).all_coeffs(); sol = sp.solve(eqs, unk, dict=True)
    assert len(sol) == 1, f'해 {sol}'; return sol[0], m
def L5_multi(it):
    tr = [ident(o) for o in it['ch']]; right = sorted(int(i) for i in it['a'].split(','))
    return ([i for i, v in enumerate(tr) if v] == right, f'{tr}')
def L5_val(it):
    q = it['q']; sol, m = unk_identity(it)
    if 'a + b 의 값' in q: v = sol[a] + sol[b]
    elif '좌변의 값' in q:
        xv = S(re.search(r'x = (−?\d+) 을 대입하면 좌변', q).group(1)); v = S(m.group(1)).subs(sol).subs(x, xv)
    else:
        tgt = re.search(r' ([abc]) 의 값', q).group(1); v = sol[SYM[tgt]]
    return (str(v) == it['a'], f'{v}')
def L5_sub1(it):
    q = it['q']; m = re.search(r'등식 (.+?) = (.+?) [이가] x에 대한', q)
    L, Rr = S(m.group(1)), S(m.group(2))
    def tr(o):
        l, r = o.split(' = '); return sp.expand(S(l) - S(r) - (L - Rr).subs(x, 1)) == 0 or sp.solve(sp.expand(S(l) - S(r)), dict=True) == sp.solve(sp.expand((L - Rr).subs(x, 1)), dict=True)
    return one_right(it, tr)
def L5_ex(it): return one_right(it, lambda o: sp.expand(S(o) - (x - 1) * x * (x + 1) - x) == 0)
T5 = {'m1-1': L5_multi, 'm1-2': L5_val, 'm2-1': L5_val, 'm2-2': L5_val, 'm3-1': L5_val, 'm3-2': L5_val, 'm4-1': L5_val, 'm4-2': L5_sub1, 'm4-3': L5_val, 'm4-4': L5_val, 'm5-1': L5_ex}
# ── 6차시 ──
def fx_of(q):
    return S(re.search(r'f\(x\) = (.+?) [을를] ', q).group(1))
def L6_rem(it):
    q = it['q']; f = fx_of(q); d = S(re.search(r'[을를] (.+?) (?:으로|로) 나누었을 때의 나머지는', q).group(1))
    Q, Rr = sp.div(f, d, x); return (str(Rr) == it['a'], f'{Rr}')
def L6_arg(it):
    d = S(re.search(r'일차식 (.+?) (?:으로|로)', it['q']).group(1)); r = sp.solve(d, x)[0]
    return one_right(it, lambda o: S(o.replace('/', '/ ')) == r)
def L6_unk(it):
    q = it['q']; m = re.search(r'f\(x\) = (.+?) [을를] (.+?) (?:으로|로) 나누었을 때의 나머지가 (−?\d+) 이다', q)
    f, d, r = S(m.group(1)), S(m.group(2)), S(m.group(3)); al = sp.solve(d, x)[0]
    if '식으로' in q: return one_right(it, lambda o: o == f'f({str(al).replace("-", "−")}) = {m.group(3)}')
    av = sp.solve(f.subs(x, al) - r, a); return (len(av) == 1 and str(av[0]) == it['a'], f'{av}')
def two_rem(q):
    m = re.search(r'f\(x\) 를 (.+?) (?:으로|로) 나눈 나머지는 (−?\d+), (.+?) (?:으로|로) 나눈 나머지는 (−?\d+) 이다', q)
    p = sp.solve(S(m.group(1)), x)[0]; r1 = S(m.group(2)); qq = sp.solve(S(m.group(3)), x)[0]; r2 = S(m.group(4))
    A, B = sp.symbols('A B'); s = sp.solve([A * p + B - r1, A * qq + B - r2], [A, B]); return p, qq, r1, r2, s[A], s[B]
def L6_two(it):
    q = it['q']; p, qq, r1, r2, A, B = two_rem(q)
    if '놓아야' in q: return one_right(it, lambda o: o.startswith('ax + b'))
    if it['type'] == 'multi':
        tr = []
        for o in it['ch']:
            l, r = o.split(' = '); tr.append(sp.expand(S(l).subs({a: A, b: B}) - S(r)) == 0)
        right = sorted(int(i) for i in it['a'].split(','))
        return ([i for i, v in enumerate(tr) if v] == right and A != 0, f'{tr} a={A}')
    return one_right(it, lambda o: sp.expand(S(o) - (A * x + B)) == 0)
def L6_ex(it):
    q = it['q']; m = re.search(r'f\(x\) 를 (.+?) (?:으로|로) 나눈 몫이 Q\(x\), 나머지가 (−?\d+) 이고, Q\(x\) 를 (.+?) (?:으로|로) 나눈 나머지가 (−?\d+) 이다\. f\((−?\d+)\)', q)
    p = sp.solve(S(m.group(1)), x)[0]; r1 = S(m.group(2)); qq = sp.solve(S(m.group(3)), x)[0]; r2 = S(m.group(4)); at = S(m.group(5))
    assert at == qq; v = (qq - p) * r2 + r1; return (str(v) == it['a'], f'{v}')
T6 = {'m1-1': L6_rem, 'm1-2': L6_rem, 'm2-1': L6_arg, 'm2-2': L6_rem, 'm3-1': L6_unk, 'm3-2': L6_unk, 'm4-1': L6_two, 'm4-2': L6_two, 'm4-3': L6_two, 'm5-1': L6_ex}
# ── 7차시 ──
def L7_fac(it):
    f = S(re.search(r'f\(x\) = (.+?) (?:의 인수|[은는] )', it['q']).group(1))
    if it['type'] == 'ox':
        d = S(re.search(r'[은는] (.+?) (?:으로|로) 나누어떨어진다', it['q']).group(1)); tr = sp.rem(f, d, x) == 0
        return ((it['a'] == 'O') == tr, f'{"O" if tr else "X"}')
    tr = [sp.rem(f, S(o), x) == 0 for o in it['ch']]; right = sorted(int(i) for i in it['a'].split(','))
    return ([i for i, v in enumerate(tr) if v] == right, f'{tr}')
def L7_unk(it):
    q = it['q']; m = re.search(r'f\(x\) = (.+?) [이가] (.+?) (?:으로|로) 나누어떨어진다', q); f = S(m.group(1)); d = S(m.group(2)); al = sp.solve(d, x)[0]
    if '식으로' in q: return one_right(it, lambda o: o == f'f({str(al).replace("-", "−")}) = 0')
    av = sp.solve(f.subs(x, al), a); return (len(av) == 1 and str(av[0]) == it['a'], f'{av}')
def L7_row(it):
    m = re.search(r'\((.+?)\) ÷ \((.+?)\)', it['q']); f = sp.Poly(S(m.group(1)), x); al = sp.solve(S(m.group(2)), x)[0]
    right = f"{str(al).replace('-', '−')} │ {'  '.join(str(c).replace('-', '−') for c in f.all_coeffs())}"
    return one_right(it, lambda o: o == right)
def L7_two(it):
    q = it['q']; m = re.search(r'f\(x\) = (.+?) [이가] \((.+?)\)\((.+?)\) (?:으로|로) 나누어떨어진다', q)
    f = S(m.group(1)); p = sp.solve(S(m.group(2)), x)[0]; qq = sp.solve(S(m.group(3)), x)[0]
    s = sp.solve([f.subs(x, p), f.subs(x, qq)], [a, b], dict=True); assert len(s) == 1; s = s[0]
    if '식으로' in q:
        P_, Q_ = str(p).replace('-', '−'), str(qq).replace('-', '−'); return one_right(it, lambda o: o == f'f({P_}) = 0 이고 f({Q_}) = 0')
    if '□' in q:
        mm = re.search(r'정리하면 (.+?) \+ b = □', q); v = sp.expand(-(f.subs(x, p) - S(mm.group(1)) - b)).subs({a: 0, b: 0})
        v2 = (S(mm.group(1)) + b).subs(s); return (str(v2) == it['a'] and sp.expand(f.subs(x, p) - (S(mm.group(1)) + b - v2)) == 0, f'{v2}')
    return (str(s[a]) == it['a'], f'a={s[a]}, b={s[b]}')
def L7_ex(it):
    m = re.search(r'\((.+?)\) ÷ \((.+?)\) 의 몫은\? \(조립제법으로 x [−+] (\d+)/(\d+) 로 나눈 몫은 (.+?) 이다\)', it['q'])
    A, B = S(m.group(1)), S(m.group(2)); Q, Rr = sp.div(A, B, x); al = sp.solve(B, x)[0]; Q2, R2 = sp.div(A, x - al, x)
    assert sp.expand(Q2 - S(m.group(5))) == 0, f'힌트 몫 틀림 {Q2}'
    return one_right(it, lambda o: sp.expand(S(o) - Q) == 0)
T7 = {'m1-1': L7_fac, 'm1-2': L7_fac, 'm2-1': L7_unk, 'm2-2': L7_unk, 'm3-1': L7_row, 'm3-2': L4_q, 'm3-3': L4_r, 'm4-1': L7_two, 'm4-2': L7_two, 'm4-3': L7_two, 'm5-1': L7_ex}
# ── 8 · 9차시: 인수분해 ──
def full_fact(e, o):
    """o 가 e 와 같고, 정수 계수로 더 쪼개지지 않는 꼴(괄호마다 기약)인가"""
    if sp.expand(S(o) - e) != 0: return False
    fac = sp.factor_list(S(o))
    body = o.replace('−', '-')
    parts = re.findall(r'\(([^()]+)\)', body)
    for pt in parts:
        pe = S(pt)
        if len(sp.factor_list(pe)[1]) > 1 or sp.factor_list(pe)[1][0][1] > 1: return False
    return True
def L8_fac(it):
    m = re.search(r'^(?:f\(x\) = )?(.+?) [을를] 인수분해 하면', it['q']); e = S(m.group(1))
    return one_right(it, lambda o: full_fact(e, o))
def L8_subX(it):
    q = it['q']; m = re.search(r'^(.+?) 에서 (.+?) = X 로 놓(?:으면|고 전개하면)', q); e = S(m.group(1)); core = S(m.group(2))
    return one_right(it, lambda o: sp.expand(S(o).subs(X, core) - e) == 0 and core.free_symbols.isdisjoint(S(o).free_symbols))
def L8_facX(it):
    e = S(re.search(r'놓은 식 (.+?) [을를] 인수분해 하면', it['q']).group(1)); return one_right(it, lambda o: sp.expand(S(o) - e) == 0)
def L8_num(it):
    e = S(re.search(r'^(.+?) 의 값은', it['q']).group(1)); return one_right(it, lambda o: int(o) == e)
T8 = {'m1-1': L8_fac, 'm1-2': L8_fac, 'm2-1': L8_fac, 'm2-2': L8_fac, 'm3-1': L8_fac, 'm3-2': L8_subX, 'm3-3': L8_fac, 'm4-1': L8_subX, 'm4-2': L8_facX, 'm4-3': L8_fac, 'm5-1': L8_num}
def L9_X(it):
    e = S(re.search(r'^(.+?) 에서 x² = X', it['q']).group(1)); return one_right(it, lambda o: sp.expand(S(o).subs(X, x**2) - e) == 0 and len(sp.factor_list(S(o))[1]) == 2)
def L9_AB(it):
    e = S(re.search(r'^(.+?) [을를] A² − B² 꼴로', it['q']).group(1))
    def tr(o):
        l, r = o.split(' − ') if o.count(' − ') == 1 else (None, None)
        if l is None: return False
        return sp.expand(S(o) - e) == 0 and re.fullmatch(r'\(.+\)²', l) is not None
    return one_right(it, tr)
def L9_root(it):
    f = S(re.search(r'f\(x\) = (.+?) [을를] 인수분해 하려고', it['q']).group(1)); return one_right(it, lambda o: f.subs(x, S(o)) == 0)
def L9_q(it): return L4_q(it)
def L9_a(it):
    q = it['q']; m = re.search(r'f\(x\) = (.+?) [이가] (.+?) [을를] 인수로 갖는다', q); f = S(m.group(1)); al = sp.solve(S(m.group(2)), x)[0]
    av = sp.solve(f.subs(x, al), a); return (len(av) == 1 and str(av[0]) == it['a'], f'{av}')
def L9_ex(it):
    n = int(re.search(r'\((\d+)³', it['q']).group(1)); v = sp.Rational(n**3 - 13 * n + 12, n * (n + 3) - 4); return (str(v) == it['a'], f'{v}')
T9 = {'m1-1': L9_X, 'm1-2': L8_fac, 'm2-1': L9_AB, 'm2-2': L8_fac, 'm3-1': L9_root, 'm3-2': L9_q, 'm3-3': L8_fac, 'm4-1': L9_a, 'm4-2': L9_q, 'm4-3': L8_fac, 'm5-1': L9_ex}
if __name__ == '__main__':
    import sys
    BM = {5: ['m1-2', 'm2-1', 'm3-1', 'm4-1'], 6: ['m1-1', 'm2-2', 'm3-2', 'm4-3'], 7: ['m1-1', 'm2-2', 'm3-2', 'm3-3'], 8: ['m1-1', 'm2-1', 'm3-1', 'm3-3'], 9: ['m1-2', 'm2-2', 'm3-1', 'm3-3']}
    TT = {5: T5, 6: T6, 7: T7, 8: T8, 9: T9}
    for w in (sys.argv[1:] or ['5', '6', '7', '8', '9']): run(int(w), TT[int(w)], BM[int(w)])
