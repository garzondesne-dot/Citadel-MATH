# 독립 검산 도구 (팩 json 의 문항 글만 읽어 다시 풂 · lNN.py 코드 안 씀)
import json, re, math
from fractions import Fraction as Fr
ROOT = __import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)), '..', '..', '..', '..', 'out') + '/'
SUPD = {'⁰': '0', '¹': '1', '²': '2', '³': '3', '⁴': '4', '⁵': '5', '⁶': '6', '⁷': '7', '⁸': '8', '⁹': '9'}

def py(s):
    s = s.replace('−', '-').replace('×', '*').replace('π', 'P').replace('ω', 'W')
    s = re.sub(r'[⁰¹²³⁴⁵⁶⁷⁸⁹]+', lambda m: '**' + ''.join(SUPD[c] for c in m.group(0)), s)
    s = re.sub(r'\|([^|]*)\|', r'A(\1)', s)
    s = s.replace(' ', '')
    s = re.sub(r'(?<=[0-9a-zA-Z)])(?=[a-zA-Z(])', '*', s)
    s = s.replace('A*(', 'A(')
    s = s.replace('A(', 'abs(').replace('P', 'pi')
    return s

def E(s, **kw):
    env = {'abs': abs, 'pi': math.pi}; env.update(kw)
    return eval(py(s), {'__builtins__': {}}, env)

def same_expr(a, b, var='x', pts=(Fr(-7, 3), Fr(-1, 2), Fr(1, 3), 2, 5, Fr(11, 4))):
    return all(E(a, **{var: p}) == E(b, **{var: p}) for p in pts)

def pred(ans, var='x'):
    """답 글자(범위) → 판정 함수"""
    a = ans.strip()
    if a == '모든 실수': return lambda t: True
    if a == '해가 없다': return lambda t: False
    m = re.fullmatch(rf'{var} ≠ (.+) 인 모든 실수', a)
    if m: c = E(m.group(1)); return lambda t: t != c
    s = a.replace('또는', ' or ').replace('≤', '<=').replace('≥', '>=').replace('≠', '!=')
    s = re.sub(rf'(?<![<>!=]){var} = ', f'{var} == ', s)
    s = s.replace('−', '-')
    return lambda t: eval(s, {'__builtins__': {}}, {var: t})

GRID = [Fr(t, 4) for t in range(-100, 101)]
def eqset(f, g, grid=GRID):
    return all(bool(f(t)) == bool(g(t)) for t in grid)

def load(n): return json.load(open(f'{ROOT}cm1-{n:02d}.json', encoding='utf8'))

def items(P):
    for mid, m in P['mons'].items():
        for v, row in enumerate(m['vers']):
            for i, it in enumerate(row): yield f'{mid}-{i+1}', v, it
    for v, row in enumerate(P['boss']['vers']):
        for i, it in enumerate(row): yield f'b-{i+1}', v, it

def right(it):
    if it['type'] == 'choice': return it['ch'][int(it['a'])]
    if it['type'] == 'multi': return [it['ch'][int(i)] for i in it['a'].split(',')]
    return it['a']

class R:
    def __init__(s, n): s.n = n; s.rows = []; s.bad = []; s.skip = []
    def ok(s, key, v, it, val, cond, note=''):
        s.rows.append((key, v, right(it) if it['type'] != 'multi' else ' · '.join(right(it)), val, cond))
        if not cond: s.bad.append((key, v, it['q'][:90], right(it), val, note))
    def choices_unique(s, key, v, it, test):
        """test(보기 글자) = 그 보기가 맞는 답인가 → 정답 하나만 True 여야"""
        tr = [c for c in it['ch'] if test(c)]
        good = tr == [right(it)] if it['type'] == 'choice' else sorted(tr) == sorted(right(it))
        s.ok(key, v, it, ' / '.join(tr), good, f'맞는 보기 = {tr}')
    def report(s):
        n0 = sum(1 for r in s.rows if r[1] == 0)
        print(f'cm1-{s.n:02d}: 검산 {len(s.rows)}줄 (판 0 {n0}) · 틀림 {len(s.bad)} · 못 읽음 {len(s.skip)}')
        for b in s.bad[:10]: print('  ❌', b)
        for k in s.skip[:10]: print('  ?', k)
