# 10 ~ 18차시 독립 검산 (📚 차시팩 #1 · 10 ~ 18 묶음 다시 보기 · 2026-12-06) — 팩 JSON 의 문항 글만 읽어 sympy 로 다시 품 · 실행: cd ws/review/v10-18 && python3 v10.py (pip: sympy)
# 독립 검산 공용(문항 글만 읽어 sympy 로 다시 품 · lNN.py 의 값은 쓰지 않음)
import json, re, sys
from sympy import *
import re as rx
from sympy.parsing.sympy_parser import parse_expr, standard_transformations, implicit_multiplication_application, convert_xor
TR = standard_transformations + (implicit_multiplication_application, convert_xor)
x, y, a, b, k, p, q = symbols('x y a b k p q', real=True)
al, be = symbols('alpha beta')
SUPM = str.maketrans('⁰¹²³⁴⁵⁶⁷⁸⁹⁻', '0123456789-')
def E(s, loc=None):
    s = s.strip().replace('−', '-').replace('×', '*').replace('÷', '/')
    s = rx.sub(r'([⁰¹²³⁴⁵⁶⁷⁸⁹⁻]+)', lambda m: '**(' + m.group(1).translate(SUPM) + ')', s)
    s = rx.sub(r'√\(', 'sqrt(', s); s = rx.sub(r'√(\d+)', r'sqrt(\1)', s)
    s = rx.sub(r'(?<![a-zA-Z])i(?![a-zA-Z])', 'I', s)
    s = s.replace('α', ' alpha ').replace('β', ' beta ').replace('conjugate( alpha )', 'conjugate(alpha)').replace('conjugate( beta )', 'conjugate(beta)')
    d = dict(x=x, y=y, a=a, b=b, k=k, p=p, q=q, I=I, alpha=al, beta=be)
    if loc: d.update(loc)
    return parse_expr(s, local_dict=d, transformations=TR)
def ans(it):
    if it['type'] == 'choice': return it['ch'][int(it['a'])]
    if it['type'] == 'multi': return [it['ch'][int(i)] for i in it['a'].split(',')]
    return it['a']
def num(s): return E(s.replace('-', '−')) if isinstance(s, str) else s
def items(no):
    P = json.load(open(__import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)), '..', '..', '..', '..', 'out', f'cm1-{no:02d}.json')))
    for mid, m in P['mons'].items():
        for v, ver in enumerate(m['vers']):
            for i, it in enumerate(ver): yield f'{mid}-{i+1}', v, it
    for v, ver in enumerate(P['boss']['vers']):
        for i, it in enumerate(ver): yield f'b-{i+1}', v, it
def eqset(s):
    """'x = 2 ± √3 i' · 'x = 2i 또는 x = −2i' · '3, −1' → 값 집합"""
    s = s.replace('x = ', '').replace(' 또는 ', ', ')
    out = set()
    for part in s.split(', '):
        if '±' in part:
            u, w = part.split('±'); u = u.strip() or '0'
            out |= {simplify(E(u) + E(w)), simplify(E(u) - E(w))}
        else: out.add(simplify(E(part)))
    return out
def run(no, solve, boss_map):
    """solve(key, q, it) → (계산값, 정답값) · 같으면 ✔"""
    bad = 0; cnt = {}; rows = []
    for key, v, it in items(no):
        k0 = boss_map.get(key, key)
        try: got, want = solve(k0, it['q'], it)
        except Exception as e: got, want = f'ERR {e}', None
        eq = lambda g, w: (g == w) if not isinstance(g, Expr) else simplify(g - w) == 0
        ok = eq(got, want)
        if ok and it['type'] == 'choice':      # 답 하나: 다른 보기를 정답으로 놓고 다시 맞춰 봄
            hits = 0
            for j in range(len(it['ch'])):
                try: g2, w2 = solve(k0, it['q'], dict(it, a=str(j))); hits += eq(g2, w2)
                except Exception: pass
            if hits != 1: ok = False; got = f'맞는 보기 {hits}개'
        cnt.setdefault(key, [0, 0]); cnt[key][0] += 1; cnt[key][1] += ok
        if not ok: bad += 1
        if not ok and bad <= 12: print('  ✗', key, v, it['q'][:90], '| 팩:', want, '| 다시:', got)
        if v == 0: rows.append((key, ans(it), got))
    print(f'cm1-{no}: 다시 푼 문항 {sum(c[0] for c in cnt.values())} · 어긋남 {bad}')
    json.dump(dict(rows=[(k_, str(a_), str(g_)) for k_, a_, g_ in rows], cnt=cnt, bad=bad), open(f'/tmp/res{no}.json', 'w'), ensure_ascii=False)
    return rows, cnt
def lhs_eq(q, pre='이차방정식 '):
    m = rx.search(pre + r'(.+?) = 0', q); return expand(E(m.group(1)))
def disc(f, v=None):
    v = v or x; P_ = Poly(f, v); A_, B_, C_ = [P_.coeff_monomial(v**i) for i in (2, 1, 0)]; return expand(B_**2 - 4*A_*C_)
KIND = lambda d: '서로 다른 두 실근' if d > 0 else '중근 (실근)' if d == 0 else '서로 다른 두 허근'
POS = lambda d: '서로 다른 두 점에서 만난다' if d > 0 else '한 점에서 만난다 (접한다)' if d == 0 else '만나지 않는다'
def ineq_text(cond, var):
    """sympy 부등식 풀이 → 'a ≤ 7' 꼴"""
    sol = solve_univariate_inequality(cond, var, relational=False)
    if sol.is_Interval:
        if sol.start == -oo: return f"{var} {'<' if sol.right_open else '≤'} {sol.end}".replace('-', '−')
        if sol.end == oo: return f"{var} {'>' if sol.left_open else '≥'} {sol.start}".replace('-', '−')
    return str(sol)
XC = Symbol('xc')
def croots(f, v=None): v = v or x; return set(simplify(r) for r in solve(f.subs(v, XC), XC))
