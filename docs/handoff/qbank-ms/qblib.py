#!/usr/bin/env python3
"""중학교 문항 은행 — 공통 도구 (🌊 설계 2 방 · 2026-12-06)
바탕 = 공통수학1 cm1lib.py(cm1-final 가지). 다른 점: 차시가 아니라 「문항 유형 하나 = 레코드 하나」로 뽑는다.
유형 틀 = f(v, rng) → 문항(dict: type · q · a · ch · sol) · v = 판 0 ~ 6(0 = 학습지 숫자 · 1 ~ 6 = 숫자만 바꾼 판).
레코드의 vers[v] 는 게임 팩 문항 꼴 그대로다(mons.mN.vers[v][i] · boss.vers[v][i] 에 그대로 넣음).
"""
import json, random, re, hashlib, os, sys

SEED0 = 20261206
SUP = str.maketrans('0123456789', '⁰¹²³⁴⁵⁶⁷⁸⁹')
def sup(n): return str(n).translate(SUP)

# ── 수 도구 ──
def is_prime(n):
    if n < 2: return False
    i = 2
    while i * i <= n:
        if n % i == 0: return False
        i += 1
    return True
def fac(n):
    """소인수분해 → {소수: 지수}"""
    d, p = {}, 2
    while p * p <= n:
        while n % p == 0: d[p] = d.get(p, 0) + 1; n //= p
        p += 1
    if n > 1: d[n] = d.get(n, 0) + 1
    return d
def val(d):
    r = 1
    for p, e in d.items(): r *= p ** e
    return r
def F(d):
    """{2:2, 3:1} → '2² × 3'"""
    return ' × '.join(f'{p}{sup(e) if e > 1 else ""}' for p, e in sorted(d.items()) if e > 0) or '1'
def gcd(a, b):
    while b: a, b = b, a % b
    return a
def lcm(a, b): return a * b // gcd(a, b)
def ndiv(n):
    r = 1
    for e in fac(n).values(): r *= e + 1
    return r
def ri(rng, lo, hi, no=()):
    while True:
        x = rng.randint(lo, hi)
        if x not in no: return x

# ── 조사 ──
_J = {'0': 1, '1': 1, '2': 0, '3': 1, '4': 0, '5': 0, '6': 1, '7': 1, '8': 1, '9': 0}
def _jong(s):
    s = re.sub(r'[\s)\]}」]+$', '', str(s)).translate(str.maketrans('⁰¹²³⁴⁵⁶⁷⁸⁹', '0123456789'))
    c = s[-1]
    if '가' <= c <= '힣': return (ord(c) - 0xAC00) % 28 != 0
    return bool(_J.get(c, 0))
def J(s, pair):
    """J(24, '은는') → '24는' · pair = 은는 · 이가 · 을를 · 과와 · 으로"""
    s = str(s)
    if pair == '으로':
        last = re.sub(r'[\s)]+$', '', s)[-1:]
        return s + ('로' if (not _jong(s) or last in '178') else '으로')
    return s + (pair[0] if _jong(s) else pair[1])

# ── 문항 만들기 (cm1lib 과 같은 꼴) ──
def _uniq(xs):
    out = []
    for x in xs:
        if x not in out: out.append(x)
    return out
def choice(rng, q, right, wrongs, sol, n=4, chk=None, keep=False):
    ws = [w for w in _uniq([str(w) for w in wrongs]) if w != str(right)][:n - 1]
    assert len(ws) >= 2, f'오답 보기가 모자람: {q}'
    ch = [str(right)] + ws
    if not keep: rng.shuffle(ch)
    return dict(type='choice', q=q, a=str(ch.index(str(right))), ch=ch, sol=sol, _chk=chk)
def multi(q, opts, sol, chk=None):
    ch = [str(o[0]) for o in opts]; a = [str(i) for i, o in enumerate(opts) if o[1]]
    assert len(set(ch)) == len(ch) and 1 <= len(a) < len(ch), f'multi 꼴: {q}'
    return dict(type='multi', q=q, a=','.join(a), ch=ch, sol=sol, _chk=chk)
def ox(q, truth, sol, chk=None):
    return dict(type='ox', q=q, a='O' if truth else 'X', ch=[], sol=sol, _chk=chk)
def number(q, a, sol, chk=None):
    assert int(a) == a and abs(int(a)) <= 9999, f'number 는 정수 · −9999 ~ 9999(룬 키패드): {q} {a}'
    return dict(type='number', q=q, a=str(int(a)), ch=[], sol=sol, _chk=chk)
def blanks(q, answers, sol, chk=None):
    return dict(type='blanks', q=q, a=','.join(str(x) for x in answers), ch=[], sol=sol, _chk=chk)
def pick(v, rng, base, pool):
    """판 0 = base(학습지 숫자) · 판 1 ~ 6 = pool(rng)"""
    return base if v == 0 else pool(rng)

# ── 유형 등록 ──
REG = {}      # id → 유형 정보
UNITS = {}    # 단원 id → 단원 정보
MIN = dict(choice=1.3, multi=1.6, ox=0.7, number=1.9, blanks=1.6)   # ⏱ 어림(분 · cm1lib 값)
LEVELS = ('기초', '기본', '산')
def unit(id, grade, name, subs):
    UNITS[id] = dict(id=id, grade=grade, name=name, subs=subs)
def qtype(id, name, sub, std, level, miscon=(), fig='none', chain=None, small=False):
    """유형 틀 등록. chain = (묶음 id, 단계, 전체 단계): 같은 묶음은 판마다 같은 씨앗 → 숫자가 이어짐(소레이드 · 산).
    small = 정답이 나올 수 있는 값이 적은 유형(O/X · 지수 등) → 「판끼리 정답 다름」 검사에서 뺌(글은 그래도 달라야 함)."""
    assert level in LEVELS and fig in ('none', 'help', 'need')
    def deco(f):
        assert id not in REG, id
        REG[id] = dict(id=id, f=f, name=name, sub=sub, std=list(std), level=level, miscon=list(miscon), fig=fig, chain=chain, small=small)
        return f
    return deco

LINT = [(r'(?<![\d.])1[a-zA-Z](?![a-zA-Z])', '「1x」 꼴'), (r'은\(는\)|이\(가\)|을\(를\)|와\(과\)', '조사 자리표시'), (r'\+ −|− −|\+ \+', '부호 겹침'),
        (r'\(\d\)의|앞 문제|(?<![범변])위의 |앞에서 |그림에서|표에서|다음 그림', '다른 칸 · 그림을 가리킴(🧩 혼자 풀림)'), (r'\*', '파이썬 기호 남음'), (r'None|nan', '빈 값')]
def _sig(it): return it['q'] + '|' + '|'.join(it['ch'])
def _ans(it):
    return it['a'] if it['type'] not in ('choice', 'multi') else ' · '.join(it['ch'][int(i)] for i in it['a'].split(','))
def _seed(seed0, key, v, att):
    return int(hashlib.md5(f'{seed0}|{key}|{v}|{att}'.encode()).hexdigest()[:12], 16)

def gen_group(ids, seed0=SEED0, tries=300):
    """유형 묶음(보통 1개 · 묶음이면 단계들)을 판 0 ~ 6 으로 뽑는다. 규칙:
    ① 판끼리 글이 다름 ② 판끼리 정답이 다름(small 유형은 뺌) ③ 묶음의 단계는 같은 판에서 같은 씨앗."""
    key = REG[ids[0]]['chain'][0] if REG[ids[0]]['chain'] else ids[0]
    out = {i: [] for i in ids}; seeds = []; seen_q = set(); seen_a = {i: set() for i in ids}; warn = []
    for v in range(7):
        for att in range(tries):
            sd = _seed(seed0, key, v, att)
            try: its = [REG[i]['f'](v, random.Random(sd)) for i in ids]
            except (AssertionError, ZeroDivisionError, IndexError, ValueError):
                if att == tries - 1: raise
                continue
            sig = '#'.join(_sig(it) for it in its)
            okq = sig not in seen_q
            oka = all(REG[i]['small'] or _ans(it) not in seen_a[i] for i, it in zip(ids, its))
            if okq and oka: break
        else:
            warn.append(f'{key} 판 {v}: {tries}번 안에 새 글 · 새 정답을 못 뽑음')
        seen_q.add(sig); seeds.append(sd)
        for i, it in zip(ids, its): seen_a[i].add(_ans(it)); out[i].append(it)
    return out, seeds, warn

def check(rid, v, it, t0):
    """기계 검산(_chk) + 글 검사 → (확인 표시, 걸린 곳 목록)"""
    lint = []; ok = '눈으로 확인'
    if it.get('_chk') is not None:
        r = it['_chk']() if callable(it['_chk']) else it['_chk']
        ok = '✅' if r else '❌'
    if it['type'] != t0: lint.append('형식이 판 0 과 다름')
    if it['type'] in ('choice', 'multi'):
        idx = [int(x) for x in it['a'].split(',')]
        if not all(0 <= i < len(it['ch']) for i in idx) or len(set(it['ch'])) != len(it['ch']): lint.append('보기 번호 · 겹침')
    if not it['sol'] or len(it['sol']) > 90: lint.append(f'풀이 길이 {len(it["sol"] or "")}(90자까지)')
    if len(it['q']) > 150: lint.append(f'문제 글 길이 {len(it["q"])}(150자까지)')
    blob = it['q'] + ' ' + ' '.join(it['ch']) + ' ' + it['sol']
    for pat, why in LINT:
        m = re.search(pat, blob)
        if m: lint.append(f'{why} — {m.group(0)!r}')
    return ok, [f'{rid} 판 {v}: {x}' for x in lint]

def build_unit(uid, seed0=SEED0):
    """단원의 모든 유형 → 레코드 목록 + 보고"""
    U = UNITS[uid]; ids = [i for i in REG if i.startswith(uid + '-')]
    groups, done = [], set()
    for i in ids:
        if i in done: continue
        c = REG[i]['chain']
        g = sorted([j for j in ids if REG[j]['chain'] and REG[j]['chain'][0] == c[0]], key=lambda j: REG[j]['chain'][1]) if c else [i]
        if c: assert [REG[j]['chain'][1] for j in g] == list(range(1, c[2] + 1)), f'묶음 단계 번호: {c[0]}'
        groups.append(g); done.update(g)
    recs, rep = [], dict(lint=[], bad=[], warn=[], rows=0, eye=0)
    for g in groups:
        out, seeds, warn = gen_group(g, seed0); rep['warn'] += warn
        for i in g:
            T = REG[i]; vers = []; chk = []
            for v, it in enumerate(out[i]):
                ok, lint = check(i, v, it, out[i][0]['type']); rep['lint'] += lint; rep['rows'] += 1
                if ok == '❌': rep['bad'].append(f'{i} 판 {v}: {it["q"]} → {_ans(it)}')
                if ok == '눈으로 확인': rep['eye'] += 1
                chk.append(ok); vers.append({k: x for k, x in it.items() if not k.startswith('_')})
            fmt = vers[0]['type']
            if fmt == 'ox' and len({x['a'] for x in vers}) < 2: rep['lint'].append(f'{i}: O/X 가 한쪽으로만 나옴')
            recs.append(dict(id=i, grade=U['grade'], unit=uid, unit_name=U['name'], sub=T['sub'], sub_name=U['subs'][T['sub']], std=T['std'],
                             type_name=T['name'], level=T['level'], fmt=fmt, min=round(MIN[fmt] * (1.3 if T['level'] == '산' else 1), 1),
                             standalone=True, miscon=T['miscon'], fig=T['fig'],
                             chain=dict(id=T['chain'][0], step=T['chain'][1], of=T['chain'][2]) if T['chain'] else None,
                             src='new', seed=dict(base=seed0, key=T['chain'][0] if T['chain'] else i, per_ver=seeds), chk=chk, vers=vers))
    return recs, rep

def write_unit(uid, outdir='out', seed0=SEED0, quiet=False):
    recs, rep = build_unit(uid, seed0)
    U = UNITS[uid]
    if outdir:
        json.dump(dict(schema='qbank-ms/1', unit=uid, unit_name=U['name'], grade=U['grade'], subs=U['subs'], records=recs),
                  open(os.path.join(outdir, f'qb-{uid}.json'), 'w', encoding='utf8'), ensure_ascii=False, indent=1)
        md = [f"# {U['name']} (중 {U['grade']}) — 문항 은행 시범 · 판 0 한눈에", '', f"> 레코드 {len(recs)}개 · 문항 {rep['rows']}줄(판 0 ~ 6) · 기계 검산 ❌ {len(rep['bad'])} · 눈으로 확인 {rep['eye']} · 글 검사 걸림 {len(rep['lint'])}", '',
              '| id | 소단원 | 유형 | 난이도 | 꼴 | 판 0 문제 | 정답 | 풀이 한 줄 |', '|---|---|---|---|---|---|---|---|']
        for r in recs:
            it = r['vers'][0]; q = it['q'] + (f" 〔{' / '.join(it['ch'])}〕" if it['ch'] else '')
            md.append(f"| {r['id']} | {r['sub_name']} | {r['type_name']} | {r['level']} | {r['fmt']} | {q} | {_ans(it)} | {it['sol']} |")
        open(os.path.join(outdir, f'qb-{uid}.md'), 'w', encoding='utf8').write('\n'.join(md) + '\n')
    if not quiet:
        print(f"{uid} {U['name']}: 레코드 {len(recs)} · 문항 {rep['rows']} · ❌ {len(rep['bad'])} · 눈 {rep['eye']} · 글 {len(rep['lint'])} · 못 뽑음 {len(rep['warn'])}")
        for x in (rep['bad'] + rep['lint'] + rep['warn'])[:12]: print('   ', x)
    return recs, rep
