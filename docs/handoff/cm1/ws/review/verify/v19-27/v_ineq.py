import sys, re
sys.path.insert(0, __import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from vlib import *
INTS = range(-60, 61)

def ineq_fn(s, var='x'):
    s = s.strip()
    p = py(s).replace('≤', '<=').replace('≥', '>=')
    return lambda t: eval(p, {'__builtins__': {}, 'abs': abs}, {var: t})

def system(body):
    parts = [x for x in re.split(r',\s*', body) if x]
    fs = [ineq_fn(x) for x in parts]
    return parts, (lambda t: all(f(t) for f in fs))

def check(n):
    P = load(n); r = R(n)
    for key, v, it in items(P):
        q = it['q']
        try:
            m = re.match(r'(?:연립부등식|부등식|이차부등식) (.+?) (?:에서|의 해는|를 만족|을 만족)', q)
            if '두 부등식을 각각 풀면' in q:
                parts, _ = system(m.group(1)); fs = [ineq_fn(x) for x in parts]
                def t1(c):
                    cs = re.split(r',\s*', c)
                    return len(cs) == 2 and all(eqset(pred(cs[i]), fs[i]) for i in range(2))
                r.choices_unique(key, v, it, t1); continue
            if '둘째 부등식' in q:
                sec = re.search(r'둘째 부등식 (.+?) 의 해는', q).group(1); f = ineq_fn(sec)
                r.choices_unique(key, v, it, lambda c: eqset(pred(c), f)); continue
            if '연립부등식으로 고치면' in q:
                body = re.match(r'부등식 (.+?) 를 연립', q).group(1); f = ineq_fn(body)
                r.choices_unique(key, v, it, lambda c: eqset(system(c)[1], f) and len(re.split(r',\s*', c)) == 2 and not any(eqset(ineq_fn(x), f) for x in re.split(r',\s*', c))); continue
            if '모든 실수 x 에 대하여' in q:          # 25 산
                cst = re.search(r'2kx (.+?) > 0', q).group(1)
                c = lambda k: E(cst.replace('+ ', '', 1) if cst.startswith('+') else '-(' + cst[2:] + ')', k=k)
                okk = lambda k: (2 * k) ** 2 - 4 * c(k) < 0        # 모든 x 에서 성립 ⟺ D < 0 (x² 계수 양수)
                # 직접 확인: 판별식 대신 x 격자에서 최솟값
                okk2 = lambda k: all(x * x + 2 * k * x + c(k) > 0 for x in [Fr(t, 8) for t in range(-200, 201)] + [-k])
                if '판별식 D 로' in q: r.choices_unique(key, v, it, lambda ch: ch == 'D < 0'); continue
                if 'D/4' in q:
                    r.choices_unique(key, v, it, lambda ch: all(E(ch, k=k) == k * k - c(k) for k in (Fr(-7, 3), 0, 1, Fr(5, 2), 4))); continue
                r.choices_unique(key, v, it, lambda ch: eqset(pred(ch, 'k'), okk2, [Fr(t, 4) for t in range(-40, 41)])); continue
            if '정수 x 가' in q and 'x ≤ a' in q:     # 23 산
                lo = E(re.search(r'x > (\S+), x ≤ a', q).group(1)); cnt = int(re.search(r'정수 x 가 (\d+)개', q).group(1))
                num = lambda a: len([t for t in INTS if lo < t <= a])
                if '정수 x 를 모두' in q: r.choices_unique(key, v, it, lambda ch: [E(x) for x in ch.split(', ')] == [t for t in INTS if lo < t <= lo + cnt]); continue
                if '될 수 있는 것을 모두' in q: r.choices_unique(key, v, it, lambda ch: num(Fr(ch.replace('−', '-'))) == cnt); continue
                r.choices_unique(key, v, it, lambda ch: eqset(pred(ch, 'a'), lambda a: num(a) == cnt, [Fr(t, 4) for t in range(-40, 41)])); continue
            if '|x| < a' in q:
                N_ = int(re.search(r'정수 x 가 (\d+)개', q).group(1)); a = [a for a in range(1, 30) if len([t for t in INTS if abs(t) < a]) == N_]
                r.ok(key, v, it, a, a == [int(it['a'])]); continue
            if 'x² + px + q < 0' in q:
                lo, hi = [E(x) for x in re.search(r'해가 (\S+) < x < (\S+) 일 때', q).groups()]
                # x² + px + q < 0 의 해가 lo<x<hi ⟺ 근이 lo, hi → 대입 두 식을 풀어 p, q
                pp = -(lo + hi); qq = lo * hi
                assert eqset(lambda t: t * t + pp * t + qq < 0, lambda t: lo < t < hi)
                r.ok(key, v, it, pp + qq, pp + qq == int(it['a'])); continue
            if '직사각형' in q:                      # 26 산
                per = int(re.search(r'둘레의 길이가 (\d+)', q).group(1)); A = int(re.search(r'넓이가 (\d+) 이상', q).group(1)); hs = per // 2
                good = lambda x: 0 < x < hs and x * (hs - x) >= A and x > hs - x
                if '맞는 식을 모두' in q:
                    r.choices_unique(key, v, it, lambda ch: ch in (f'x({hs} − x) ≥ {A}', f'x > {hs} − x')); continue
                if '정리하여 풀면' in q:
                    r.choices_unique(key, v, it, lambda ch: eqset(pred(ch), lambda x: x * (hs - x) >= A)); continue
                r.choices_unique(key, v, it, lambda ch: eqset(pred(ch), good)); continue
            if '일 때 절댓값 기호를 없앤 식은' in q:   # 24 m3-1
                body = re.match(r'부등식 (.+?) 에서', q).group(1); f = ineq_fn(body); dom = ineq_fn(re.search(r'에서 (x ≥ \S+) 일 때', q).group(1))
                G = [t for t in GRID if dom(t)]
                inner = re.search(r'\|([^|]*)\|', body).group(1); rhs = body.split('<')[1]
                # 식 고르기: 좌변 = 절댓값 안의 식 그대로(x ≥ 기준이면 0 이상) · 우변 그대로 · 부등호 그대로
                r.choices_unique(key, v, it, lambda ch: '<' in ch and '>' not in ch and same_expr(ch.split('<')[0], inner) and same_expr(ch.split('<')[1], rhs)); continue
            if '기준이 되는 두 수' in q:
                body = re.match(r'부등식 (.+?) 에서', q).group(1); ins = re.findall(r'\|([^|]*)\|', body)
                zs = sorted(-E(i, x=0) for i in ins)
                r.choices_unique(key, v, it, lambda ch: sorted(E(x) for x in ch.split(', ')) == zs); continue
            m2 = re.search(r'에서 (x [<≥] \S+) 일 때의 해는', q)
            if m2:
                body = re.match(r'부등식 (.+?) 에서', q).group(1); f = ineq_fn(body); dom = ineq_fn(m2.group(1))
                r.choices_unique(key, v, it, lambda ch: eqset(pred(ch), lambda t: f(t) and dom(t))); continue
            m3 = re.match(r'(?:연립부등식|부등식|이차부등식) (.+?) ?(?:에서 |의 |를 |을 )(?:해는|정수인 해의 개수는|만족시키는 정수 x 의 개수는|만족시키는 정수 x 중 가장 큰 수는|만족시키는 x 의 값의 범위는|만족시키는 양수 x 의 값의 범위는)', q)
            if m3:
                parts, f = system(m3.group(1))
                if '(단, x > 0)' in q or '양수 x' in q: f0 = f; f = lambda t: f0(t) and t > 0
                if '개수' in q: val = len([t for t in INTS if f(t)]); r.ok(key, v, it, val, val == int(it['a'])); continue
                if '가장 큰' in q: val = max(t for t in INTS if f(t)); r.ok(key, v, it, val, val == int(it['a'])); continue
                r.choices_unique(key, v, it, lambda ch: eqset(pred(ch), f)); continue
            r.skip.append((key, v, q[:80]))
        except Exception as e:
            r.skip.append((key, v, q[:60], repr(e)[:80]))
    r.report(); return r

if __name__ == '__main__':
    for n in map(int, sys.argv[1:]): check(n)
