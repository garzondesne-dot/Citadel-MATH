"""🏰 성채 4층 · 함수 중단원 학습지 (층별 v3 양식 · 머리 2026-11-30) — 학생용 + 교사용"""
import sys, json, re, math, contextlib, io
sys.path.insert(0, '/home/user/citadel-math/tools/worksheet')
import wslib
from wslib import v, BL, header, page, CSS, BALANCE, teacher
from playwright.sync_api import sync_playwright
OUT = '/tmp/claude-0/c4/'
pk = json.load(open(OUT + 'c4.json', encoding='utf8')); R = {r['id']: r for r in pk['rooms']}
src = open('/home/user/citadel-math/docs/handoff/design/castle-chain/gen_chain_ws.py', encoding='utf8').read()
EX_CH = re.search(r"EXTRA = '''(.*?)'''", src, re.S).group(1)
EX_W = re.search(r"EXTRA = '''(.*?)'''", open('/home/user/citadel-math/docs/handoff/design/castle-ws/gen_castle_ws.py', encoding='utf8').read(), re.S).group(1)
EXTRA = EX_W + EX_CH.replace('body { font-size:9.7pt; line-height:1.45; }', '') + '''
body { font-size:9.6pt; line-height:1.5; }
.rm { break-inside:avoid; }
.wk.sm { margin-top:0.8mm; }
.gs { display:flex; gap:4mm; margin:1mm 0 0 3mm; } .g { text-align:center; font-size:9pt; }
.gl { display:flex; gap:6mm; align-items:center; margin:1mm 0 0 3mm; }
'''
s, m, l = BL['s'], BL['m'], BL['l']
S = '<b style="color:#d32f2f">★</b>'; CIRC = '①②③④⑤'
def ev(e, x):
    e = re.sub(r'(\d)x', r'\1*x', e.replace('^', '**')); return eval(e, {'x': x})
def svg(spec, W=104, H=104):
    body, win = spec.split('@'); x0, x1, y0, y1 = map(float, win.split(','))
    sx = lambda x: (x - x0) / (x1 - x0) * W; sy = lambda y: H - (y - y0) / (y1 - y0) * H
    o = [f'<svg width="{W}" height="{H}" viewBox="0 0 {W} {H}" xmlns="http://www.w3.org/2000/svg">']
    for gx in range(math.ceil(x0), int(x1) + 1): o.append(f'<line x1="{sx(gx):.1f}" y1="0" x2="{sx(gx):.1f}" y2="{H}" stroke="#e2e2e2"/>')
    for gy in range(math.ceil(y0), int(y1) + 1): o.append(f'<line x1="0" y1="{sy(gy):.1f}" x2="{W}" y2="{sy(gy):.1f}" stroke="#e2e2e2"/>')
    o.append(f'<rect x="0" y="0" width="{W}" height="{H}" fill="none" stroke="#999"/>')
    o.append(f'<line x1="0" y1="{sy(0):.1f}" x2="{W}" y2="{sy(0):.1f}" stroke="#222" stroke-width="1.2"/><line x1="{sx(0):.1f}" y1="0" x2="{sx(0):.1f}" y2="{H}" stroke="#222" stroke-width="1.2"/>')
    F = 'font-family="DejaVu Serif" font-style="italic" font-size="10"'
    o.append(f'<text x="{W-8}" y="{sy(0)-3:.1f}" {F}>x</text><text x="{sx(0)+3:.1f}" y="9" {F}>y</text><text x="{sx(0)-9:.1f}" y="{sy(0)+10:.1f}" {F}>O</text>')
    for part in body.split(';'):
        part = part.strip(); dash = part.startswith('--'); part = part.lstrip('-')
        mm = re.match(r'y=(\S+)\s*([\[\(])?\s*(-?[\d.]+)?,?\s*(-?[\d.]+)?\s*([\]\)])?', part)
        f = mm.group(1); a = float(mm.group(3)) if mm.group(3) else x0; b = float(mm.group(4)) if mm.group(4) else x1
        lo, hi = max(a, x0), min(b, x1)
        pts = [f'{sx(lo+(hi-lo)*i/200):.1f},{sy(ev(f, lo+(hi-lo)*i/200)):.1f}' for i in range(201) if y0 - 2 <= ev(f, lo+(hi-lo)*i/200) <= y1 + 2]
        da = 'stroke-dasharray="4 3"' if dash else ''
        o.append(f'<polyline fill="none" stroke="{"#777" if dash else "#1a56c4"}" stroke-width="1.8" {da} points="{" ".join(pts)}"/>')
        for ep, br in ((a, mm.group(2)), (b, mm.group(5))):
            if br and x0 < ep < x1:
                o.append(f'<circle cx="{sx(ep):.1f}" cy="{sy(ev(f, ep)):.1f}" r="3" fill="{"#1a56c4" if br in "[]" else "#fff"}" stroke="#1a56c4" stroke-width="1.4"/>')
    return ''.join(o) + '</svg>'
def OPTS(*xs, per=1):
    rows = [xs[i:i+per] for i in range(0, len(xs), per)]
    return '<div class="sub">' + '<br>'.join(' &nbsp;&nbsp; '.join(r) for r in rows) + '</div>'
def cases(a, b):
    return f'<span style="display:inline-flex;align-items:center;vertical-align:middle"><span style="font-size:20pt;line-height:1;margin-right:1mm">{{</span><span style="line-height:1.35">{a}<br>{b}</span></span>'
G4 = ['y=-x (-5,0); y=x^2 [0,5) @-3,3,-4,4', 'y=-3x (-5,0); y=-x^2 [0,5) @-3,3,-4,4', 'y=x (-5,0); y=x+1 [0,5) @-3,3,-4,4']
G13 = 'y=2x-3; --y=x @-2,6,-2,7'
# (방, 문제 HTML, 칸 종류 0=칸 없음 · 1=쉬움 · 2=보통, 정답, 풀이 한 줄)
F4 = [
 ('q01', f'두 집합 {v("X = {−1, 0, 1}")} 과 {v("Y = {0, 1, 2, 4}")} 에 대하여 {v("X")} 에서 {v("Y")} 로의 함수인 것을 모두 고르시오.' + OPTS(*[v(t) for t in ('⑴ y = x + 1', '⑵ y = x² + 1', '⑶ y = 2x', '⑷ y = |x| + 3')], per=4), 1, '⑴, ⑵', '⑶ x = 1 → 2 ✔ 이지만 x = −1 → −2 ∉ Y · ⑷ x = 0 → 3 ∉ Y'),
 ('q02', f'정의역이 {v("{1, 3}")} 인 두 함수 {v("f(x) = x + a")}, {v("g(x) = x² + bx + 4")} 에 대하여 {v("f = g")} 일 때, 상수 {v("a")}, {v("b")}의 값을 구하시오.', 1, 'a = 1, b = −3', 'f(1) = g(1) → 1 + a = 5 + b · f(3) = g(3) → 3 + a = 13 + 3b'),
 ('q03', f'정의역과 공역이 실수 전체일 때, 보기에서 일대일대응, 항등함수, 상수함수를 각각 모두 고르시오.' + OPTS(*[v(t) for t in ('ㄱ. y = 4', 'ㄴ. y = −3x + 2', 'ㄷ. y = x', 'ㄹ. y = −x² + 2')], per=4) + f'<div class="sub">일대일대응 : {m} &nbsp; 항등함수 : {m} &nbsp; 상수함수 : {m}</div>', 0, '일대일대응 ㄴ, ㄷ · 항등 ㄷ · 상수 ㄱ', 'ㄹ 은 x = ±1 에서 같은 값'),
 ('q04', f'실수 전체에서 정의된 함수 중 {v("x ≥ 0")} 일 때와 {v("x < 0")} 일 때 식이 다른 함수의 그래프이다. 일대일대응인 것을 고르시오.<div class="gs">' + ''.join(f'<div class="g">⑴⑵⑶'[0:0] + f'<div class="g">{"⑴⑵⑶"[i]}<br>{svg(g)}</div>' for i, g in enumerate(G4)) + '</div>', 0, '⑵', '⑵ = 늘 감소 · 치역 = 실수 전체 · ⑴ 0 근처 두 번 · ⑶ y ∈ [0, 1) 빈 곳'),
 ('q06', f'두 함수 {v("f(x) = x + 2")}, {v("g(x) = 2x² − 3")} 에 대하여 다음을 구하시오.<div class="sub">⑴ {v("(g∘f)(0)")} &nbsp;&nbsp; ⑵ {v("(g∘g)(1)")} &nbsp;&nbsp; ⑶ {v("(f∘g)(x)")}</div>', 2, '⑴ 5 ⑵ −1 ⑶ 2x² − 1', 'g(2) = 5 · g(−1) = −1 · 2x² − 3 + 2'),
 ('q07', f'두 함수 {v("f(x) =")} {cases(v("x − 2 (x ≥ 3)"), v("3x + 1 (x < 3)"))} 와 {v("g(x) = x² + 2x")} 에 대하여 {v("(f∘g)(1)")} 의 값을 구하시오.', 2, '1', 'g(1) = 3 → f(3) = 3 − 2 (x ≥ 3 쪽)'),
 ('q08', f'두 함수 {v("f(x) = 3x + 2")}, {v("g(x) = 6x − 7")} 에 대하여 {v("(f∘h)(x) = g(x)")} 를 만족시키는 함수 {v("h(x)")} 를 구하시오.', 2, 'h(x) = 2x − 3', '3h(x) + 2 = 6x − 7 → 3h(x) = 6x − 9'),
 ('q09', f'두 함수 {v("f")}, {v("g")}의 역함수가 존재하고 {v("(g∘f)(x) = 3x + 1")} 일 때, {v("(f")}<sup>−1</sup>{v("∘g")}<sup>−1</sup>{v(")(7)")} 의 값을 구하시오.', 2, '2', 'f⁻¹∘g⁻¹ = (g∘f)⁻¹ → 3k + 1 = 7'),
 ('q10', f'함수 {v("f(x) = 2x − 8")} 에 대하여 다음을 구하시오.<div class="sub">⑴ {v("f")}<sup>−1</sup>{v("(4)")} 의 값 &nbsp;&nbsp; ⑵ 역함수 {v("y = f")}<sup>−1</sup>{v("(x)")}</div>', 2, '⑴ 6 ⑵ y = (1/2)x + 4', '2x − 8 = 4 → x = 6 · x = 2y − 8'),
 ('q11', f'섭씨온도 {v("x")} °C 를 화씨온도 {v("y")} °F 로 바꾸는 함수는 {v("y = (9/5)x + 32")} 이다.<div class="sub">⑴ 이 함수의 역함수를 구하시오. &nbsp;&nbsp; ⑵ 화씨온도 68 °F 는 섭씨온도로 몇 °C 인가?</div>', 2, '⑴ y = (5/9)(x − 32) ⑵ 20 °C', '(5/9)(68 − 32) = 20'),
 ('q13', f'함수 {v("y = f(x)")} 의 그래프(격자 한 칸 = 1)와 점선 {v("y = x")} 가 그림과 같다. 다음을 구하시오.<div class="gl">{svg(G13, 130, 130)}<div class="sub" style="line-height:2.3">⑴ {v("(f∘f)(2)")}<br>⑵ {v("f")}<sup>−1</sup>{v("(5)")}<br>⑶ {v("(f∘f)")}<sup>−1</sup>{v("(3)")}</div></div>', 1, '⑴ −1 ⑵ 4 ⑶ 3', 'f(x) = 2x − 3 · f(2) = 1, f(1) = −1 · f(4) = 5 · f(f(3)) = 3'),
 ('q14', f'두 함수 {v("f(x) = x + a")}, {v("g(x) =")} {cases(v("x² (x ≥ a)"), v("2x − 6 (x < a)"))} 에 대하여 {v("(g∘f)(2) + (f∘g)(4) = 56")} 을 만족시키는 모든 실수 {v("a")}의 값의 합을 구하시오.', 3, '0', 'a ≤ 4: (2 + a)² + 16 + a = 56 → a = −9, 4 · a > 4: (2 + a)² + 2 + a = 56 → a = 5 · 합 0'),
]
CH = {
 'q05': (f'두 집합 {v("X = {x | 0 ≤ x ≤ 2}")} 와 {v("Y = {y | 1 ≤ y ≤ 7}")} 에 대하여 {v("X")} 에서 {v("Y")} 로의 함수 {v("f(x) = ax + b")} 가 일대일대응일 때, 상수 {v("a")}, {v("b")}의 순서쌍 {v("(a, b)")} 를 모두 구하는 풀이 과정과 답을 쓰시오.',
   [f'일대일대응인 일차함수 → 정의역의 양 끝은 공역의 {m}에 하나씩 대응', f'{v("a > 0")} 일 때 : {v("f(0)")} = {s} , {v("f(2)")} = {s}', f'{v("a > 0")} 일 때 {v("(a, b)")} = {m}', f'{v("a < 0")} 일 때 : {v("f(0) = 7")}, {v("f(2) = 1")} → {v("(a, b)")} = {m}', f'그러므로 {v("(a, b)")} = {l}'],
   f'{v("a > 0")} 이면 오른쪽 위로, {v("a < 0")} 이면 오른쪽 {m}로 가는 직선', 4, '① 양 끝 ② 1 · 7 ③ (3, 1) ④ (−3, 7) 👑 (3, 1), (−3, 7) · 💡 아래'),
 'q12': (f'함수 {v("f(x) = ax + b")} 가 {v("f(2) = 3")} 과 {v("f")}<sup>−1</sup>{v("(−1) = 4")} 를 만족시킬 때, {v("f(−3)")} 의 값을 구하는 풀이 과정과 답을 쓰시오. (단, {v("a")}, {v("b")}는 상수)',
   [f'{v("f")}<sup>−1</sup>{v("(−1) = 4")} → {v("f")}( {s} ) = {s}', f'{v("f(2) = 3")} → {l}', f'{v("f(4) = −1")} → {l}', f'두 식을 풀면 {v("a")} = {s} , {v("b")} = {s}', f'그러므로 {v("f(−3)")} = {s}'],
   f'{v("f")}<sup>−1</sup>{v("(q) = p")} 이면 {v("f(p)")} = {m}', 4, '① 4 · −1 ② 2a + b = 3 ③ 4a + b = −1 ④ −2 · 7 👑 13 · 💡 q'),
}
ORDER = ['q01', 'q02', 'q03', 'q04', 'q05', 'q06', 'q07', 'q08', 'q09', 'q10', 'q11', 'q12', 'q13', 'q14']
FD = {x[0]: x for x in F4}
def tag(rid, extra=''):
    r = R[rid]; no = rid[1:]; boss = r.get('boss')
    t = f'<b>{"👑 " if boss else ""}{no}</b><span class="pill">🏰 4층 {no}번 방 · {r["no"]}차시 뒤 열림</span>' + extra
    if boss: t += f'<span class="pill bs">👑 보스 방 · 열린 방의 {pk["bossPct"]}%를 처치하면 열림</span>'
    return t
def chain(rid, essay):
    prob, steps, hint, _, _ = CH[rid]; r = R[rid]; n = len(r['vers'][0]); assert n == len(steps), (rid, n)
    t = tag(rid, f'<span class="pill ch">⚔ 소레이드 · {n}단계</span><span class="pill ph">📷 서술형</span>')
    rows = '<br>'.join(f'{"👑" if i == n - 1 else CIRC[i]} {S}{x}' for i, x in enumerate(steps))
    return (f'<div class="rm"><div class="tagl">{t}</div>{prob}<div class="pf">{rows}</div><div class="hint">💡 근거 : {hint}</div>'
            f'<div class="essay"><b>✍ 서술형 답</b> <span class="mini">({r["note"]})</span>' + '<div class="ln"></div>' * max(2, int(essay // 6)) + '</div></div>')
def body(E, M, B, Sx):
    how = ('<div class="how"><b>🏰 성채던전 4층과 같은 문제 · 같은 숫자</b>예요. 먼저 여기에 풀고, 캠프 → 🏰 성채던전 4층의 그 방에서 답을 넣어 보세요. '
           '꼬리표의 차시 수업을 하면 방이 열려요. 한 번 틀리면 방의 숫자가 바뀌어요. '
           '<span class="pill ph">📷 서술형</span> = ⚔ 소레이드 빈칸을 채우고 ✍ 서술형 답을 손으로 써서 📷 찍어 올리면 통과(📜 서술 조각 +1).</div>')
    out = [how]
    for rid in ORDER:
        if rid in CH: out.append(chain(rid, Sx)); continue
        _, html, k, a, sol = FD[rid]; boss = R[rid].get('boss')
        h = {0: 0, 1: E, 2: M, 3: B}[k]
        work = f'<div class="wk{" sm" if k == 1 else ""}" style="height:{h}mm">✏ 풀이</div>' if h else ''
        out.append(f'<div class="rm{" boss" if boss else ""}"><div class="tagl">{tag(rid)}</div>{html}{work}</div>')
    return ''.join(out)
TITLE = '🏰 성채 4층 · 함수'; RNG = '공통수학2 Ⅲ-1. 함수 중단원 · 성채던전 4층과 같은 문제 (14문항)'
GOAL = '① 함수 단원의 문제를 스스로 풀어 본다. ② 서술형은 소레이드 단계로 나누어 풀이를 끝까지 쓴다.'
def mk(E, M, B, Sx, out, n):
    h = header(TITLE, RNG); g = f'<div class="goal"><b>학습목표</b> {GOAL}</div>'
    pages = page(h, g, body(E, M, B, Sx), '', f'- {TITLE} (1/{n}) -') + ''.join(page(h, '', '', '', f'- {TITLE} ({i}/{n}) -') for i in range(2, n + 1))
    html = f"<!DOCTYPE html><html><head><meta charset='utf-8'><style>{CSS}{EXTRA}</style></head><body>{pages}</body></html>"
    with sync_playwright() as p:
        b = p.chromium.launch(); pg = b.new_page(); pg.set_content(html); pg.wait_for_timeout(300)
        pg.evaluate(BALANCE.replace('if (pages.length < 2) return;', ''))
        bot = pg.evaluate("""() => [...document.querySelectorAll('.col')].map(c=>{const k=c.lastElementChild;return k?Math.round((k.getBoundingClientRect().bottom-c.closest('.page').getBoundingClientRect().top)*25.4/96):0})""")
        pg.pdf(path=out, format='A4', print_background=True, prefer_css_page_size=True); b.close()
    return bot
N = int(sys.argv[1]) if len(sys.argv) > 1 else 2
ok = lambda bt: max(bt) <= 281
E, M, B, Sx = 4, 8, 12, 12
bt = mk(E, M, B, Sx, OUT + '_t.pdf', N); print('기본', bt)
if not ok(bt): sys.exit('넘침')
while M < 22 and ok(mk(E, M + 2, B + 2, Sx, OUT + '_t.pdf', N)): M += 2; B += 2
while ok(mk(E, M, B, Sx + 6, OUT + '_t.pdf', N)): Sx += 6
while M < 30 and ok(mk(E, M + 2, B + 4, Sx, OUT + '_t.pdf', N)): M += 2; B += 4
bt = mk(E, M, B, Sx, OUT + 'castle4-ws.pdf', N); print('쉬움', E, '보통', M, '보스', B, '서술형', Sx, bt)
ans = [(f'{"👑 " if R[r].get("boss") else ""}{r[1:]} · 4층 {r[1:]}번 방 ({R[r]["no"]}차시 뒤)', f'<b>{FD[r][3]}</b><br><span style="font-weight:400;color:#555">{FD[r][4]}</span>') if r in FD else
       (f'{r[1:]} · 4층 {r[1:]}번 방 📷 서술형 ({R[r]["no"]}차시 뒤)', f'<b>{CH[r][4]}</b><br><span style="font-weight:400;color:#555">' + ' / '.join(f'{"👑" if i == len(R[r]["vers"][0]) - 1 else CIRC[i]} {it.get("say", "")}' for i, it in enumerate(R[r]['vers'][0])) + '</span>') for r in ORDER]
with contextlib.redirect_stdout(io.StringIO()):
    teacher(OUT + 'castle4-ws-teacher.pdf', TITLE, '성채던전 4층 14방', [
        '🏰 성채던전 4층 14방의 첫 판과 같은 문제 · 같은 숫자. 학생에게 나눠 주는 용도.',
        f'방 번호 = 문항 번호 · 꼬리표의 차시 수업을 하면 그 방이 열림 · 👑 14 는 열린 방의 {pk["bossPct"]}%를 처치하면 열림.',
        '한 번 틀리면 방의 숫자가 바뀜 → 이 정답은 첫 판에만 맞음. 📷 05 · 12 는 풀이를 사진으로 내면 AI 가 채점.'], ans)
print('교사용 끝')
