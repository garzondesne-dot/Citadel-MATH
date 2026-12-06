from ck import *
def degs(s):
    """화면 식 → 항 차례대로 x 차수 목록"""
    e = s.replace('−', '+-').replace(' ', '')
    terms = [u for u in e.split('+') if u]
    out = []
    for u in terms:
        m = re.search(r'x([⁰¹²³⁴⁵⁶⁷⁸⁹]*)', u)
        out.append(0 if not m else (1 if not m.group(1) else int(''.join(str(SUPS.index(ch)) for ch in m.group(1)))))
    return out
# ── 1차시 ──
def L1_order(it):
    p = re.search(r'다항식 (.+?) [을를] x에 대하여', it['q']).group(1)
    return one_right(it, lambda o: eq(o, p) and degs(o) == sorted(degs(o), reverse=True) and len(set(degs(o))) == len(degs(o)))
def L1_ycoef(it):
    p = S(re.search(r'다항식 (.+?) [을를] y에', it['q']).group(1))
    co = sp.Poly(p, y).coeff_monomial(y**2)
    return one_right(it, lambda o: sp.expand(S(o) - co) == 0)
def L1_AB(it):
    q = it['q']; A = grab(q, 'A'); B = grab(q, 'B'); op = re.search(r'A ([+−]) B 를', q).group(1)
    r = S(A) + S(B) if op == '+' else S(A) - S(B)
    return one_right(it, lambda o: sp.expand(S(o) - r) == 0)
def L1_paren(it): return one_right(it, lambda o: o == 'A − B − C')
def L1_ABC(it):
    q = it['q']; A, B, C = S(grab(q, 'A')), S(grab(q, 'B')), S(grab(q, 'C'))
    return one_right(it, lambda o: sp.expand(S(o) - (A - B - C)) == 0)
def L1_simp(it):
    A_, B_, C_ = sp.symbols('A B C')
    return one_right(it, lambda o: sp.expand(parse_expr(o.replace('−', '-'), local_dict={'A': A_, 'B': B_, 'C': C_}, transformations=TR) - ((A_ - 2*B_) - (C_ + A_))) == 0)
def L1_m2BC(it):
    q = it['q']; B, C = S(grab(q, 'B')), S(grab(q, 'C'))
    return one_right(it, lambda o: sp.expand(S(o) - (-2*B - C)) == 0)
def L1_sums(it):
    q = it['q']; Sv = S(grab(q, 'A + B')); U = S(grab(q, '2A − B'))
    Av = sp.expand((Sv + U) / 3); Bv = sp.expand(Sv - Av)
    assert all(cf.is_integer for cf in sp.Poly(Av, x).all_coeffs()), 'A 계수 정수 아님'
    if '없애고' in q:
        return one_right(it, lambda o: o.startswith('두 식을 변끼리 더한다'))
    return one_right(it, lambda o: sp.expand(S(o) - Av) == 0)
def L1_B(it):
    q = it['q']; Sv = S(grab(q, 'A + B')); Av = S(grab(q, 'A'))
    return one_right(it, lambda o: sp.expand(S(o) - (Sv - Av)) == 0)
def L1_profit(it):
    q = it['q']; cost = S(re.search(r'비용이 (.+?) \(원\)', q).group(1)); rev = S(re.search(r'수입이 (.+?) \(원\)', q).group(1))
    return one_right(it, lambda o: sp.expand(S(o) - (rev - cost)) == 0)
def L1_X(it):
    q = it['q']; A = S(grab(q, 'A')); T = S(re.search(r'A \+ X = (.+?)[을를] 만족', q).group(1).strip())
    return one_right(it, lambda o: sp.expand(S(o) - (T - A)) == 0)
T1 = {'m1-1': L1_order, 'm1-2': L1_ycoef, 'm2-1': L1_AB, 'm2-2': L1_AB, 'm3-1': L1_AB, 'm3-2': L1_AB, 'm4-1': L1_paren, 'm4-2': L1_ABC, 'm4-3': L1_simp, 'm4-4': L1_m2BC,
      'm5-1': L1_sums, 'm5-2': L1_sums, 'm5-3': L1_B, 'm6-1': L1_profit, 'B1': L1_order, 'B2': L1_AB, 'B3': L1_ABC, 'B4': L1_X}
# ── 2차시 ──
def expand_q(it, pat=r'^(.+?) [을를] 전개하면'):
    src = re.search(pat, it['q']).group(1); return sp.expand(S(src))
def L2_exp(it):
    e = expand_q(it); return one_right(it, lambda o: sp.expand(S(o) - e) == 0)
def L2_coef(it):
    m = re.search(r'^(.+?) [을를] 전개했을 때 (.+?) 의 계수는', it['q']); e = sp.expand(S(m.group(1))); mono = S(m.group(2))
    co = sp.Poly(e, *sorted(e.free_symbols, key=str)).coeff_monomial(mono)
    return (str(co) == it['a'], f'{co}')
def L2_ox(it):
    m = re.search(r'^(.+?) = (.+?) 이다', it['q']); tr = sp.expand(S(m.group(1)) - S(m.group(2))) == 0
    return ((it['a'] == 'O') == tr, f'{"O" if tr else "X"}')
def L2_sub(it):
    q = it['q']; src = re.search(r'^(.+?) [을를] 전개하려고', q).group(1); core = re.search(r'\. (.+?) = t 로', q).group(1)
    e = S(src); cr = S(core)
    def tr(o):
        oo = S(o).subs(t, cr); return sp.expand(oo - e) == 0
    return one_right(it, tr)
T2 = {'m1-1': L2_exp, 'm1-2': L2_coef, 'm2-1': L2_exp, 'm2-2': L2_exp, 'm3-1': L2_exp, 'm3-2': L2_exp, 'm4-1': L2_ox, 'm4-2': L2_exp, 'm4-3': L2_exp,
      'm5-1': L2_sub, 'm5-2': lambda it: (lambda e: one_right(it, lambda o: sp.expand(S(o) - e) == 0))(sp.expand(S(re.search(r'놓은 식 (.+?) [을를] 전개하면', it['q']).group(1)))), 'm5-3': L2_exp, 'm6-1': L2_exp, 'B1': L2_coef, 'B2': L2_exp, 'B3': L2_exp, 'B4': L2_exp}
# ── 3차시 ──
def L3_formula(it):
    q = it['q']; m = re.search(r'^(.+?) 와 (.+?) 의 값을 알 때, (.+?) 을 구하는 식은', q)
    target = S(m.group(3))
    return one_right(it, lambda o: sp.expand(S(o) - target) == 0)
def L3_val(it):
    q = it['q']
    sy = sp.symbols('u v w', real=True)
    if 'a + b + c =' in q:
        s1 = int(grab(q, 'a + b + c').replace('−', '-')); s2 = int(grab(q, 'ab + bc + ca').replace('−', '-'))
        return (int(it['a']) == s1 * s1 - 2 * s2, f'{s1*s1-2*s2}')
    if 'a² + b² + c² =' in q:
        d2 = int(grab(q, 'a² + b² + c²')); s2 = int(grab(q, 'ab + bc + ca'))
        return (int(it['a']) == d2 + 2 * s2, f'{d2+2*s2}')
    if 'x − y =' in q:
        d = int(grab(q, 'x − y').replace('−', '-')); p = int(grab(q, 'xy').replace('−', '-'))
        u, w = sp.symbols('u w'); sol = sp.solve([u - w - d, u * w - p], [u, w]); vals = {sp.nsimplify(sp.expand(s[0]**3 - s[1]**3)) for s in sol}
        return (vals == {int(it['a'])} and all(s[0].is_real for s in sol), f'{vals} 실근 {all(s[0].is_real for s in sol)}')
    s1 = int(grab(q, 'a + b').replace('−', '-')); p = int(grab(q, 'ab').replace('−', '-'))
    u, w = sp.symbols('u w'); sol = sp.solve([u + w - s1, u * w - p], [u, w])
    k = 2 if 'a² + b²' in q else 3
    vals = {sp.nsimplify(sp.expand(s[0]**k + s[1]**k)) for s in sol}
    return (vals == {int(it['a'])} and all(s[0].is_real for s in sol), f'{vals} 실근 {all(s[0].is_real for s in sol)}')
def L3_box(it):
    q = it['q']; Sa = int(re.search(r'겉넓이가 (\d+)', q).group(1)); d2 = int(re.search(r'제곱이 (\d+)', q).group(1))
    # 실제 직육면체가 있나: 양수 a,b,c 정수 찾아보기
    ok3 = any(2 * (p * r + r * s + s * p) == Sa and p * p + r * r + s * s == d2 for p in range(1, 15) for r in range(1, 15) for s in range(1, 15))
    if 'ab + bc + ca 의 값은' in q: return (int(it['a']) == Sa // 2 and ok3, f'{Sa//2} · 상자 있음 {ok3}')
    if '나타내면' in q: return one_right(it, lambda o: o == 'a² + b² + c²')
    s = sp.sqrt(d2 + Sa); return (s == int(it['a']) and ok3, f'{s} · 상자 있음 {ok3}')
def L3_irr(it):
    k = int(re.search(r'x = √(\d+) \+ 1', it['q']).group(1)); xx = sp.sqrt(k) + 1; yy = sp.sqrt(k) - 1
    v = sp.expand(xx**3 + yy**3); return one_right(it, lambda o: sp.simplify(S(o) - v) == 0)
T3 = {'m1-1': L3_formula, 'm1-2': L3_val, 'm2-1': L3_formula, 'm2-2': L3_val, 'm3-1': L3_formula, 'm3-2': L3_val, 'm4-1': L3_box, 'm4-2': L3_box, 'm4-3': L3_val, 'm4-4': L3_box,
      'm5-1': L3_formula, 'm5-2': L3_val, 'm6-1': L3_irr, 'B1': L3_val, 'B2': L3_val, 'B3': L3_val, 'B4': L3_val}
# ── 4차시 ──
def div2(it):
    m = re.search(r'\((.+?)\) ÷ \((.+?)\)', it['q']); A, B = S(m.group(1)), S(m.group(2)); return sp.div(A, B, x)
def L4_q(it):
    Q, Rr = div2(it); return one_right(it, lambda o: sp.expand(S(o) - Q) == 0)
def L4_r(it):
    Q, Rr = div2(it)
    if it['type'] == 'number': return (str(Rr) == it['a'], f'{Rr}')
    return one_right(it, lambda o: sp.expand(S(o) - Rr) == 0)
def L4_bqr(it):
    q = it['q']; m = re.search(r'^(.+?) [을를] (.+?) (?:으로|로) 나누면 몫이 (.+?), 나머지가 (.+?) 이다', q)
    A, B, Q, Rr = [S(g) for g in m.groups()]
    assert sp.expand(B * Q + Rr - A) == 0 and sp.degree(Rr, x) < sp.degree(B, x), '조건 자체가 틀림'
    return one_right(it, lambda o: sp.expand(S(o) - A) == 0 and o.startswith('(' + m.group(2) + ')(' + m.group(3) + ')'))
def L4_ox(it):
    m = re.search(r'^(.+?) = \((.+?)\)\((.+?)\) \+ (.+?) 이므로, (.+?) [을를] (.+?) (?:으로|로) 나누었을 때의 나머지는 (.+?) 이다', it['q'])
    A = S(m.group(1)); assert sp.expand(S(m.group(2)) * S(m.group(3)) + S(m.group(4)) - A) == 0
    Q, Rr = sp.div(S(m.group(5)), S(m.group(6)), x); tr = sp.expand(Rr - S(m.group(7))) == 0
    return ((it['a'] == 'O') == tr, f'{"O" if tr else "X"}')
def L4_findB(it):
    q = it['q']
    if '다항식 B' not in q: return L4_q(it)
    m = re.search(r'다항식 (.+?) [을를] 다항식 B 로 나누었더니 몫이 (.+?), 나머지가 (.+?) 이었다', q)
    A, Q, Rr = [S(g) for g in m.groups()]; Bv, rr = sp.div(A - Rr, Q, x); assert rr == 0
    if '구하는 식' in q: return one_right(it, lambda o: sp.expand(sp.simplify(S(o)) - Bv) == 0)
    return one_right(it, lambda o: sp.expand(S(o) - Bv) == 0)
def L4_exact(it):
    q = it['q']; m = re.search(r'\(?(.+?) \+ a\)? (?:가|÷) \(?(.+?)\)? (?:으로|로|를|을|의) ', q)
    A0, B = S(m.group(1)), S(m.group(2)); aa = sp.Symbol('aa')
    Q, Rr = sp.div(A0 + aa, B, x)
    if '뜻은' in q: return one_right(it, lambda o: o == '나머지가 0 이다')
    if '몫은?' in q: return one_right(it, lambda o: sp.expand(S(o) - Q) == 0)
    if '나머지는?' in q: return one_right(it, lambda o: sp.expand(S(o).subs(a, aa) - Rr) == 0)
    av = sp.solve(Rr, aa)
    return (len(av) == 1 and str(av[0]) == it['a'] and sp.degree(A0, x) == 3, f'a = {av} · 차수 {sp.degree(A0, x)}')
def L4_area(it):
    q = it['q']; A = S(re.search(r'넓이가 (.+?) 인', q).group(1)); B = S(re.search(r'가로의 길이가 (.+?) 일 때', q).group(1))
    Q, Rr = sp.div(A, B, x); assert Rr == 0
    return one_right(it, lambda o: sp.expand(S(o) - Q) == 0)
T4 = {'m1-1': L4_q, 'm1-2': L4_r, 'm2-1': L4_q, 'm2-2': L4_r, 'm3-1': L4_bqr, 'm3-2': L4_ox, 'm4-1': L4_findB, 'm4-2': L4_findB,
      'm5-1': L4_exact, 'm5-2': L4_exact, 'm5-3': L4_exact, 'm5-4': L4_exact, 'm6-1': L4_area, 'B1': L4_q, 'B2': L4_r, 'B3': L4_bqr, 'B4': L4_exact}
if __name__ == '__main__':
    import sys
    which = sys.argv[1:] or ['1', '2', '3', '4']
    TB = {1: (T1, ['B1', 'B2', 'B3', 'B4']), 2: (T2, ['B1', 'B2', 'B3', 'B4']), 3: (T3, ['B1', 'B2', 'B3', 'B4']), 4: (T4, ['B1', 'B2', 'B3', 'B4'])}
    for w in which:
        tb_, bm = TB[int(w)]; run(int(w), tb_, bm)
