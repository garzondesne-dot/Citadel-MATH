#!/usr/bin/env python3
"""독립 검산기 — 중 1 소인수분해 (🌊 설계 2 방 · 2026-12-06)
생성기(qblib · units)를 불러오지 않는다. out/qb-m1-01.json 의 「문제 글 · 보기」만 읽고 처음부터 다시 풀어 정답 칸과 견준다.
실행: python3 verify/v_m1_01.py [json 파일…]   (파일을 안 주면 out/qb-m1-01.json)
"""
import json, re, sys
from math import gcd, isqrt

SUPS = str.maketrans('⁰¹²³⁴⁵⁶⁷⁸⁹', '0123456789')
def ints(s): return [int(x) for x in re.findall(r'\d+', s.translate(str.maketrans('', '', '⁰¹²³⁴⁵⁶⁷⁸⁹')))]
def prime(n): return n > 1 and all(n % k for k in range(2, isqrt(n) + 1))
def divisors(n): return [k for k in range(1, n + 1) if n % k == 0]
def lcm(a, b): return a * b // gcd(a, b)
def fval(s):
    """'2³ × 3 × 5' → 120 (글자를 수로)"""
    r = 1
    for part in s.split('×'):
        m = re.fullmatch(r'\s*(\d+)([⁰¹²³⁴⁵⁶⁷⁸⁹]*)\s*', part)
        if not m: raise ValueError(s)
        r *= int(m.group(1)) ** int(m.group(2).translate(SUPS) or 1)
    return r
def fbases(s): return [int(re.match(r'\s*(\d+)', p).group(1)) for p in s.split('×')]
def fexps(s): return {int(m.group(1)): int(m.group(2).translate(SUPS) or 1) for m in re.finditer(r'(\d+)([⁰¹²³⁴⁵⁶⁷⁸⁹]*)', s)}
def is_pf(s, n):
    """보기 s 가 n 의 바른 소인수분해인가: 값이 같고 · 밑이 모두 소수이고 · 밑이 겹치지 않음"""
    b = fbases(s); return fval(s) == n and all(prime(x) for x in b) and len(set(b)) == len(b)
def one(ch, ok):
    hit = [i for i, c in enumerate(ch) if ok(c)]
    assert len(hit) == 1, f'맞는 보기가 {len(hit)}개'
    return str(hit[0])
def many(ch, ok): return ','.join(str(i) for i, c in enumerate(ch) if ok(c))
FORMS = r'((?:\d+[⁰¹²³⁴⁵⁶⁷⁸⁹]*)(?: × \d+[⁰¹²³⁴⁵⁶⁷⁸⁹]*)*)'

TRUTH = {'1은 소수이다.': 'X', '2는 소수 중에서 하나뿐인 짝수이다.': 'O', '모든 소수는 홀수이다.': 'X', '합성수는 약수가 3개 이상인 수이다.': 'O',
         '9는 홀수이므로 소수이다.': 'X', '가장 작은 합성수는 4이다.': 'O', '자연수는 소수와 합성수로만 이루어져 있다.': 'X'}

def solve(rid, q, ch):
    t = rid.split('-', 2)[2]; n = ints(q)
    if t == 't01': return 'O' if prime(n[0]) else 'X'
    if t == 't02': return one(ch, lambda c: prime(int(c)))
    if t == 't03': return str(sum(1 for k in range(n[0], n[1] + 1) if prime(k)))
    if t == 't04': return many(ch, lambda c: len(divisors(int(c))) >= 3)
    if t == 't05': return TRUTH[q]
    if t == 't06':
        m = re.match(r'(\d+)([⁰¹²³⁴⁵⁶⁷⁸⁹]+)', q); return str(int(m.group(1)) ** int(m.group(2).translate(SUPS)))
    if t == 't07':
        prod = q.split('를 거듭제곱')[0].split('을 거듭제곱')[0]; target = fval(prod); cnt = {}
        for x in fbases(prod): cnt[x] = cnt.get(x, 0) + 1
        return one(ch, lambda c: fval(c) == target and fexps(c) == cnt)
    if t == 't08':
        m = re.match(r'(\d+)([⁰¹²³⁴⁵⁶⁷⁸⁹]+)', q); return f'{m.group(1)},{m.group(2).translate(SUPS)}'
    if t == 't09':
        big, a = n[0], n[1]; k = 0
        while big > 1: assert big % a == 0; big //= a; k += 1
        return str(k)
    if t in ('t10', 'c1-1'): return one(ch, lambda c: is_pf(c, n[0]))
    if t == 't11': return many(ch, lambda c: prime(int(c)) and n[0] % int(c) == 0)
    if t == 't12':
        x = n[0]; a = b = 0
        while x % 2 == 0: x //= 2; a += 1
        while x % 3 == 0: x //= 3; b += 1
        assert x == 1; return str(a + b)
    if t == 't13': return str(sum(p for p in divisors(n[0]) if prime(p)))
    if t == 'c1-2':
        N = n[0]
        def odd(p):
            e = 0; x = N
            while x % p == 0: x //= p; e += 1
            return e % 2 == 1
        return many(ch, lambda c: odd(int(c)))
    if t == 'c1-3':
        N = n[0]; return str(next(k for k in range(1, N + 1) if isqrt(N * k) ** 2 == N * k))
    if t == 't15':
        N = fval(re.match(FORMS, q).group(1)); return str(len(divisors(N)))
    if t == 't16': return str(len(divisors(n[0])))
    if t == 't17':
        N = fval(re.search('다음 중 ' + FORMS, q).group(1)); return many(ch, lambda c: N % fval(c) == 0)
    if t == 't18': return str(max(k for k in divisors(n[0]) if n[1] % k == 0))
    if t in ('t19', 't23'):
        A, B = [fval(x) for x in re.findall(FORMS, q.split('두 수 ')[1])[:2]]
        want = gcd(A, B) if t == 't19' else lcm(A, B)
        return one(ch, lambda c: fval(c) == want)
    if t == 't20': return 'O' if gcd(n[0], n[1]) == 1 else 'X'
    if t == 't21': return str(max(k for k in range(1, n[0] + 1) if n[0] % k == 0 and n[1] % k == 0))
    if t in ('t22', 't24'): return str(next(k for k in range(1, n[0] * n[1] + 1) if k % n[0] == 0 and k % n[1] == 0))
    if t == 't25':
        g, l, a = n[:3]; hit = [b for b in range(1, l + 1) if gcd(a, b) == g and lcm(a, b) == l]
        assert len(hit) == 1; return str(hit[0])
    if t == 'c2-1': return one(ch, lambda c: c == '최소공배수')       # 가장 작은 정사각형의 한 변 = 두 변의 공배수 중 가장 작은 수
    if t == 'c2-2': return str(next(k for k in range(1, n[0] * n[1] + 1) if k % n[0] == 0 and k % n[1] == 0))
    if t == 'c2-3':
        a, b, s = n[0], n[1], n[2]; side = next(k for k in range(1, a * b + 1) if k % a == 0 and k % b == 0)
        assert s == side, '문제 글의 한 변이 틀림'; return str(s * s // (a * b))
    raise KeyError(f'풀이기가 없는 유형: {rid}')

ALONE = re.compile(r'앞 문제|위의 |앞에서 |그림에서|표에서|다음 그림|\(\d\)의')
def run(path):
    d = json.load(open(path, encoding='utf8')); bad = []; n = 0; chains = {}
    for r in d['records']:
        assert len(r['vers']) == 7, r['id']
        for v, it in enumerate(r['vers']):
            n += 1
            try: got = solve(r['id'], it['q'], it['ch'])
            except Exception as e: got = f'풀지 못함({e})'
            if got != it['a']: bad.append(f"{r['id']} 판 {v}: 정답 칸 {it['a']} ≠ 다시 푼 값 {got} — {it['q']}")
            if ALONE.search(it['q']): bad.append(f"{r['id']} 판 {v}: 다른 칸을 가리킴(혼자 풀림 ✗)")
            if it['type'] == 'number' and not re.fullmatch(r'-?\d{1,4}', it['a']): bad.append(f"{r['id']} 판 {v}: 키패드 범위 밖 {it['a']}")
        if len({it['q'] + '|'.join(it['ch']) for it in r['vers']}) < 7: bad.append(f"{r['id']}: 판끼리 같은 글이 있음")
        if r['chain']: chains.setdefault(r['chain']['id'], []).append(r)
    for cid, rs in chains.items():           # 묶음: 같은 판의 단계들이 같은 수를 쓰는가(문제 글 첫 문장의 수)
        for v in range(7):
            heads = {tuple(ints(r['vers'][v]['q'].split('.')[0])) for r in rs}
            if len(heads) != 1: bad.append(f'{cid} 판 {v}: 단계마다 숫자가 다름 {heads}')
    return n, bad

if __name__ == '__main__':
    files = sys.argv[1:] or ['out/qb-m1-01.json']; total = 0; allbad = []
    for f in files:
        n, bad = run(f); total += n; allbad += [f'{f}: {b}' for b in bad]
    print(f'독립 검산: 문항 {total}줄 · 틀림 {len(allbad)}')
    for b in allbad[:20]: print('  ❌', b)
    sys.exit(1 if allbad else 0)
