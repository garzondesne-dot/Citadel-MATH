# 독립 검산 도구 (1~9차시 · 판 0~6 전부) — 문항 글만 읽어 sympy 로 다시 품
import json, re, sys
import sympy as sp
from sympy.parsing.sympy_parser import parse_expr, standard_transformations, implicit_multiplication_application, convert_xor
ROOT = __import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)), '..', '..', '..', '..', 'out')
SYM = {k: sp.Symbol(k) for k in 'xyzabctXpq'}
x, y, z, a, b, c, t, X = [SYM[k] for k in 'xyzabctX']
SUPS = '⁰¹²³⁴⁵⁶⁷⁸⁹'
TR = (standard_transformations + (implicit_multiplication_application, convert_xor))
def S(s):
    s = s.strip().replace('−', '-').replace('×', '*').replace('÷', '/').replace('·', '*').replace('{', '(').replace('}', ')')
    s = re.sub(f'[{SUPS}]+', lambda m: '**' + ''.join(str(SUPS.index(ch)) for ch in m.group(0)), s)
    s = re.sub(r'√(\d+)', r'sqrt(\1)', s)
    return parse_expr(s, local_dict=SYM, transformations=TR)
def eq(e1, e2): return sp.simplify(sp.expand(S(e1) if isinstance(e1, str) else e1) - sp.expand(S(e2) if isinstance(e2, str) else e2)) == 0
def grab(q, lab, stops=(', ', ' 일 때', ' 이고', ' 이다', '을 만족', '를 만족', ' 을 ', ' 를 ', ' 이 ', ' 가 ', ' 로 ', ' 으로 ', ' 의 ', ' 에서 ', '이다', ' (단')):
    i = q.index(lab + ' = ') + len(lab) + 3; rest = q[i:]
    j = min([rest.index(st) for st in stops if st in rest] + [len(rest)])
    return rest[:j].strip()
def ans(it):
    if it['type'] == 'choice': return it['ch'][int(it['a'])]
    if it['type'] == 'multi': return [it['ch'][int(i)] for i in it['a'].split(',')]
    return it['a']
class R:
    def __init__(s): s.rows = []; s.bad = []
def run(no, table, bossmap):
    P = json.load(open(f'{ROOT}/cm1-{no:02d}.json'))
    out = []
    keys = []
    for mid, m in P['mons'].items():
        for v, items in enumerate(m['vers']):
            for i, it in enumerate(items): keys.append((f'{mid}-{i+1}', v, it, f'{mid}-{i+1}'))
    for v, items in enumerate(P['boss']['vers']):
        for i, it in enumerate(items): keys.append((f'b-{i+1}', v, it, bossmap[i]))
    bad = 0; cnt = {}
    for key, v, it, tk in keys:
        f = table.get(tk)
        if f is None: out.append((key, v, '— 검산기 없음')); continue
        try: ok, msg = f(it)
        except Exception as e: ok, msg = False, f'오류 {type(e).__name__}: {e}'
        cnt[key] = cnt.get(key, 0) + 1
        if not ok: bad += 1; print(f'  ❌ {no}차시 {key} 판 {v}: {msg} | {it["q"][:120]} | 답 {ans(it)} | 보기 {it["ch"]}')
        if v == 0: out.append((key, v, msg))
    print(f'{no}차시: 문항 {len(keys)}줄 독립 검산 · ❌ {bad}')
    return out
# 보기 검사: 정답 하나만 맞는지(식 보기)
def one_right(it, truth):
    """truth(option글) → 참/거짓 · 정답 보기만 참이어야"""
    rs = [truth(o) for o in it['ch']]
    good = rs[int(it['a'])] and sum(rs) == 1
    return good, ('정답 하나 ✔' if good else f'보기 참거짓 {rs}')
