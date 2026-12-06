# 공통수학1 레이드용 학습지 생성기 (📚 차시팩 #1 · 2026-12-06 · 6차시 v3 양식 · wslib.py 원문 CSS)
#   학습지 몬스터 · 형성평가 문항 = 차시 팩 판 0 그대로(out/cm1-NN.json) → 학습지 ↔ 게임 숫자가 저절로 같음
#   차시마다 글 칸(전시 확인 · 생각 열기 · STEP 빈칸 · 오늘 정리 · 그림) = ws/spec/wsNN.json
#   쪽 나누기 = 브라우저 안에서 칸을 재어 단에 차례로 채움(넘치면 다음 단 · 다음 쪽 · 문항 수는 줄이지 않음 · a9ef715)
#   쓰는 법: PLAYWRIGHT_BROWSERS_PATH=/opt/pw-browsers python3 ws/gen_ws.py <차시 번호> <출력 폴더> [teacher]
#   결과: (cm1-NN차시) 레이드용_v1.pdf · …교사용_v1.pdf · cm1-NN-crops.json(칸 위치 · 쪽 · 0~1)
import json, os, re, sys, html, random, base64
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
sys.path[:0] = [os.environ.get('WSLIB', ''), os.path.join(ROOT, '..', '..', '..', 'tools', 'worksheet'), '/home/user/Citadel-MATH/tools/worksheet']  # wslib.py = hero-v2 tools/worksheet (이 가지에는 없음 · WSLIB 로 바꿀 수 있음)
from wslib import CSS, v, GAME
from playwright.sync_api import sync_playwright

NO = int(sys.argv[1]); OUT = sys.argv[2]; TEACHER = len(sys.argv) > 3 and sys.argv[3] == 'teacher'
P = json.load(open(os.path.join(ROOT, 'out', f'cm1-{NO:02d}.json'), encoding='utf8'))
SPF = os.path.join(HERE, 'spec', f'ws{NO:02d}.json')
SP = json.load(open(SPF, encoding='utf8')) if os.path.exists(SPF) else {}
S = '<b style="color:#d32f2f">★</b>'
NOTE = re.compile(r'\s*\(\s*;\s*는 행을 나누는 표시\s*\)')
CIRC = '①②③④⑤⑥⑦⑧'


def mat(s):
    """(a  b ; c  d) → 큰 괄호 행렬(두 줄) · 칸 = 띄어쓰기 두 칸 · 행 = ;"""
    def one(m):
        body = m.group(1)
        if ' ; ' not in body and not re.search(r'\S\s{2,}\S', body): return m.group(0)   # 「&gt;」 의 ; 는 행 표시가 아님(🐞 「(단, a > 0)」)
        rows = [re.split(r'\s{2,}', r.strip()) for r in body.split(' ; ')]
        if any(len(r) == 1 and not r[0] for r in rows): return m.group(0)
        tr = ''.join('<tr>' + ''.join(f'<td>{c}</td>' for c in r) + '</tr>' for r in rows)
        return f'<span class="mx"><table>{tr}</table></span>'
    return re.sub(r'\(([^()]*(?: ; |\S\s{2,}\S)[^()]*)\)', one, NOTE.sub('', s))


def tx(s):
    """문항 글 → HTML (행렬 · 이탤릭 · 줄바꿈)"""
    return v(mat(html.escape(s, quote=False))).replace('\n', '<br>')


def fill(s, ans_cls='m'):
    """{{답}} → 빈칸(학생) · 빨간 답(교사)"""
    def r(m):
        a = m.group(1)
        if TEACHER: return f'<span class="bl {ans_cls} ta">{tx(a)}</span>'
        return f'<span class="bl {"s" if len(a) <= 3 else ans_cls}"></span>'
    out, last = '', 0
    for m in re.finditer(r'\{\{(.+?)\}\}', s):
        out += tx(s[last:m.start()]) + r(m); last = m.end()
    return out + tx(s[last:])


def fig(name, w=None):
    if not name: return ''
    f = os.path.join(HERE, 'figs', f'{name}.svg')
    if not os.path.exists(f): return f'<div class="mini" style="color:#c00">[그림 없음: {name}]</div>'
    svg = open(f, encoding='utf8').read()
    # 그림 속 글꼴 = DejaVu · Noto 만 (img 안 SVG 는 쪽 CSS 를 못 써서 한글이 Liberation · Inter 로 바뀌던 것)
    svg = re.sub(r"font-family:\s*([^;\"]+)", lambda m: m.group(0) if 'Noto Sans CJK' in m.group(1) or 'Serif' in m.group(1) else "font-family: 'DejaVu Sans', 'Noto Sans CJK KR'", svg)
    b64 = base64.b64encode(svg.encode('utf8')).decode()
    return f'<div class="fig"><img src="data:image/svg+xml;base64,{b64}" style="width:{w or 70}mm"></div>'


def answer(it):
    if it['type'] in ('choice',): return it['ch'][int(it['a'])]
    if it['type'] == 'multi': return ', '.join(CIRC[int(i)] for i in it['a'].split(','))
    return it['a'].replace('-', '−')


def show_opts(it):
    return it['type'] == 'multi' or bool(re.search(r'고르|옳은 것|맞는 것|해당하는', it['q']))


def ans_line(it, hard=False):
    """★ 답 칸 + 풀이 칸(넉넉히 · a9ef715)"""
    t = it['type']
    if t == 'ox':
        a = f'<span class="ta">{it["a"]}</span>' if TEACHER else ''
        line = f'{S} ( O / X ) {a}'
    elif show_opts(it):
        opts = ' '.join(f'<span class="opt">{CIRC[i]} {tx(c)}</span>' for i, c in enumerate(it['ch']))
        line = f'<div class="opts">{opts}</div>{S} 답 : <span class="bl m{" ta" if TEACHER else ""}">{answer(it) if TEACHER else ""}</span>'
    else:
        line = f'{S} 답 : <span class="bl l{" ta" if TEACHER else ""}">{tx(answer(it)) if TEACHER else ""}</span>'
    h = 0 if t == 'ox' else round((20 if hard else 15) * SP.get('sp', 1.0), 1)  # spec 「sp」 = 풀이 칸 배율(기본 1 · 쪽이 하나 더 넘칠 때 0.8 등)
    sol = f'<div class="tsol">💡 {tx(it["sol"])}</div>' if TEACHER else ''
    return f'<div class="al">{line}</div>{sol}<div class="sp" style="height:{h}mm"></div>'


def stem_split(qs):
    """소문항 글들의 공통 앞부분 = 문제 글 · 나머지 = (1) (2) …"""
    if len(qs) < 2: return '', qs
    a = os.path.commonprefix(qs)
    cut = max((a.rfind(b) + len(b) for b in ('. ', '다. ', ') ') if a.rfind(b) >= 0), default=0)
    if cut < 12: return '', qs
    return a[:cut].strip(), [q[cut:].strip() for q in qs]


blocks = []   # (cell id, html)
# ── 도입 ──
rv = SP.get('review') or []
if not rv and P['steps'][0].get('say'): rv = []
review_html = ''
if rv:
    review_html = '<div class="review"><b>🔁 전시 확인</b> <span class="mini">(지난 시간)</span><br>' + '<br>'.join(f'{CIRC[i]} {fill(x)}' for i, x in enumerate(rv)) + '</div>'
op = SP.get('open') or {}
open_lead = op.get('lead') or P['steps'][0].get('say', '')
oqs = op.get('qs') or []
blocks.append(('open', f'<h3>생각 열기 🔍</h3><div class="open">{fill(open_lead)}' + ''.join(f'<div class="q">{CIRC[i]} {fill(x)}</div>' for i, x in enumerate(oqs)) + f'{fig(op.get("fig"), op.get("figw"))}</div>'))
# ── STEP ──
cons = [s for s in P['steps'] if s['kind'] == 'concept']
words_all = []
for k, c in enumerate(cons, 1):
    cs = (SP.get('concepts') or {}).get(c['id'], {})
    lines = cs.get('text') or [c.get('say', '')]
    words = cs.get('words') or [m for x in lines for m in re.findall(r'\{\{(.+?)\}\}', x)]
    words = list(dict.fromkeys(words)); random.Random(NO * 10 + k).shuffle(words)
    wb = f'<div class="word">낱말 상자 [ {" · ".join(tx(w) for w in words)} ]</div>' if words and not cs.get('nowords') else ''
    body = ''.join(f'<div class="cl">{fill(x)}</div>' for x in lines)
    ex = ''.join(f'<div class="mini cex">{fill(x)}</div>' for x in cs.get('ex', []))
    chk = ''
    if c.get('check'):
        ck = c['check']; a = f' <span class="ta">{ck["a"]}</span>' if TEACHER else ''
        chk = f'<div class="chk">✔ <b>확인</b> {tx(ck["q"])} ( O / X ){a}</div>'
    blocks.append((c['id'], f'<h3>STEP {k} {tx(c["title"])}</h3>{wb}<div class="box">{body}{fig(cs.get("fig"), cs.get("figw"))}{ex}</div>{chk}'))
# ── 몬스터 ──
mons = [s for s in P['steps'] if s['kind'] == 'monster']
k = 0
for st in mons:
    m = P['mons'][st['id']]; items = m['vers'][0]
    extra = st['title'].startswith('🌱'); hard = '⛰' in st['title']
    name = re.sub(r'^(🌱 여유 문제 · )?문제 \d+ · ', '', st['title']).replace(' ⛰', '').replace('🌱 여유 문제 · ', '')
    ov = (SP.get('mons') or {}).get(st['id'], {})
    stem, subs = (ov['stem'], ov['subs']) if ov.get('subs') else stem_split([x['q'] for x in items])
    if extra:
        head = f'<div class="mon"><b class="addc">🌱 여유 문제</b> <span class="nm">{tx(name)} · 일찍 끝나면 도전</span></div>'
        star = ''
    else:
        k += 1
        head = f'<div class="mon"><b class="ex">👾 몬스터 {k}</b> <span class="nm">{tx(name)}{" · ⛰ 산" if hard else ""}</span></div>'
        star = GAME('소레이드 ★ 칸' if hard else '★ 칸만')
    qn = f'문제 {k})' if not extra else '여유)'
    if len(items) == 1:
        body = f'<div class="q"><b class="ex">{qn}</b> {tx(subs[0] if ov.get("subs") else items[0]["q"])} {star}</div>{fig(ov.get("fig"), ov.get("figw"))}{ans_line(items[0], hard)}'
    else:
        body = f'<div class="q"><b class="ex">{qn}</b> {tx(stem) if stem else ""} {star}</div>{fig(ov.get("fig"), ov.get("figw"))}'
        for i, (it, sq) in enumerate(zip(items, subs), 1):
            body += f'<div class="q sub">({i}) {tx(sq)}</div>{ans_line(it, hard)}'
    if extra: blocks.append((st['id'], f'<div class="add">{head}{body.replace(S, "")}</div>'))
    else: blocks.append((st['id'], head + body))
# ── 오늘 정리 ──
rc = SP.get('recap') or [f'{tx(c["title"])} : {tx(c.get("say", ""))}' for c in cons]
blocks.append(('recap', '<h3>📝 오늘 정리</h3><div class="box recap">' + ''.join(f'<div class="cl">{fill(x) if "{{" in x else (x if "<" in x else tx(x))}</div>' for x in rc) + '</div>'))
# ── 형성평가 ──
bo = P['boss']; bq = ''
for i, it in enumerate(bo['vers'][0], 1):
    q = (SP.get('boss') or {}).get(str(i)) or it['q']
    bq += f'<div class="q">{i}. {tx(q)}</div>{ans_line(it)}'
cons_names = ' '.join(f'<span class="cb"></span>{tx(c["title"])}' for c in cons)
blocks.append(('sum', f'<div class="fa"><div class="tt">✔ {NO}차시 형성평가 <span class="mini" style="font-weight:400">(혼자 풀기 · {bo["items"]}문항)</span>{GAME("보스")}</div>'
               f'<div class="mon"><b class="ex">👑 보스</b> <span class="nm">{tx(SP.get("boss_name", "형성평가 수호자"))}</span></div>{bq}'
               f'<div class="mini" style="border-top:1px dashed #9bb;padding-top:1.5mm">맞은 개수 <span class="bl s"></span> / {bo["items"]} &nbsp;어려웠던 부분<br>{cons_names}</div></div>'
               '<div class="add mini">🎯 <b>더 해 보고 싶다면</b> — 🌱 여유 문제 · 캠프의 복습 허수아비</div>'))
blocks.append(('stamp', '<div class="stampwrap"><div class="stamp"><span>확인 도장</span></div></div>'))

EXTRA = '''
body { font-family:'Noto Sans CJK KR','DejaVu Sans','Noto Color Emoji',sans-serif; } /* ✔ ⛰ 위첨자 = DejaVu · 그림 글자 = 이모지 (FreeSerif · Inter 막음) */
.col { display:flex; flex-direction:column; overflow:hidden; } .page { display:flex; flex-direction:column; } .cols { flex:1; min-height:0; }
.ex { color:#2a4a8a; } body { font-size:10.2pt; line-height:1.55; } .q { margin:1.2mm 0; } .q.sub { margin:1.4mm 0 0.6mm 0; }
.hd .l { width:34mm; } .hd .rr { width:50mm; }
.word { border:1px dashed #9ab; padding:1mm 2mm; font-size:9pt; margin:1mm 0; }
.mon { display:flex; align-items:center; gap:2mm; margin:2.4mm 0 0.5mm 0; } .mon .nm { font-size:8.6pt; color:#6b5a40; }
.review { border:1px solid #9bb; background:#f4f8fb; border-radius:2mm; padding:1.5mm 2.5mm; margin:1.5mm 0 2mm 0; font-size:9.4pt; line-height:1.8; }
.open { border:1px solid #c9b48a; background:#fffaf0; border-radius:2mm; padding:1.4mm 2.4mm; margin:1mm 0 1.5mm 0; font-size:9.4pt; }
.chk { border:1px dashed #8aa; border-radius:1.5mm; padding:0.8mm 2mm; font-size:8.8pt; margin:1mm 0; }
.cl { margin:0.6mm 0; line-height:1.75; } .cex { margin-top:0.8mm; } .recap .cl { line-height:1.6; }
.al { margin:0.8mm 0 0 3mm; } .sp { border-left:2px solid #e3e7ef; margin-left:3mm; }
.opts { margin:0.4mm 0 0.6mm 0; line-height:1.8; } .opt { margin-right:3mm; }
.mx { display:inline-block; vertical-align:middle; margin:0 1mm; } .mx table { border-collapse:separate; border-spacing:3mm 0; border-left:1.4px solid #222; border-right:1.4px solid #222; border-radius:2.2mm; padding:0 0.6mm; line-height:1.35; }
.mx td { text-align:center; padding:0; font-size:9.8pt; }
.fig { text-align:center; margin:1mm 0; } .fig img { max-width:100%; }
.ta { color:#c0392b; font-weight:700; text-align:center; } .bl.ta { padding:0 1mm; height:auto; vertical-align:middle; } .tsol { color:#c0392b; font-size:8.4pt; margin:0.3mm 0 0 3mm; }
.stampwrap { margin-top:auto; padding-top:2mm; }
'''
rng_txt = f'공통수학1 {P["unit"]} ({NO}차시) · 레이드용 v1'
HD = f'''<div class="hd"><div class="l"><div class="s">한국항만물류고등학교</div><div class="m" style="font-size:14pt;padding:2mm 0">공통수학1</div></div>
<div class="c"><div class="t">학 습 과 정 · {NO}차시</div><div class="r">{tx(rng_txt)}</div></div>
<div class="rr"><div>학년     반     번</div><div>이름</div></div></div>'''
goal = f'<div class="goal"><b>학습목표</b> {tx(P["goal"])}{" <b style=color:#c0392b>[교사용 정답]</b>" if TEACHER else ""}</div>'
pool = ''.join(f'<div class="blk" data-cell="{cid}">{h}</div>' for cid, h in blocks)
page_tpl = HD.replace('\n', '')
JS = r'''
(() => {
  const pool = [...document.querySelectorAll('#pool > .blk')], book = document.getElementById('book');
  let pages = [], col = null, ci = 0;
  const newPage = (first) => {
    const pg = document.createElement('div'); pg.className = 'page';
    pg.innerHTML = HD + (first ? FIRST : '') + '<div class="cols"><div class="col"></div><div class="col"></div></div><div class="pno"></div>';
    book.appendChild(pg); pages.push(pg); return pg;
  };
  let pg = newPage(true); let cols = pg.querySelectorAll('.col'); ci = 0; col = cols[0];
  const over = (c) => c.scrollHeight > c.clientHeight + 1;
  const next = () => { ci++; if (ci > 1) { pg = newPage(false); cols = pg.querySelectorAll('.col'); ci = 0; } col = cols[ci]; };
  const tooTall = [];
  for (const b of pool) {
    col.appendChild(b);
    if (over(col)) { if (col.children.length > 1) { col.removeChild(b); next(); col.appendChild(b); } if (over(col)) tooTall.push(b.dataset.cell); }
  }
  pages.forEach((p, i) => p.querySelector('.pno').textContent = `- ${NO}차시 (${i + 1}/${pages.length}) -`);
  document.getElementById('pool').remove();
  const cells = {};
  for (const b of document.querySelectorAll('.blk')) {
    const p = b.closest('.page'), pr = p.getBoundingClientRect(), r = b.getBoundingClientRect();
    cells[b.dataset.cell] = { p: pages.indexOf(p), x: +((r.left - pr.left) / pr.width).toFixed(4), y: +((r.top - pr.top) / pr.height).toFixed(4), w: +(r.width / pr.width).toFixed(4), h: +(r.height / pr.height).toFixed(4) };
  }
  const rv = document.querySelector('.review'); if (rv) { const p = rv.closest('.page'), pr = p.getBoundingClientRect(), r = rv.getBoundingClientRect(); cells.review = { p: 0, x: +((r.left - pr.left) / pr.width).toFixed(4), y: +((r.top - pr.top) / pr.height).toFixed(4), w: +(r.width / pr.width).toFixed(4), h: +(r.height / pr.height).toFixed(4) }; }
  const bottoms = [...document.querySelectorAll('.col')].map(c => { const k = [...c.children].pop(); if (!k) return 0; const pr = c.closest('.page').getBoundingClientRect(); return Math.round((k.getBoundingClientRect().bottom - pr.top) * 25.4 / 96); });
  return { pages: pages.length, cells, tooTall, bottoms };
})()
'''
doc = f"<!DOCTYPE html><html><head><meta charset='utf-8'><style>{CSS}{EXTRA}</style></head><body><div id='book'></div><div id='pool' style='width:90mm'>{pool}</div></body></html>"
os.makedirs(OUT, exist_ok=True)
name = f'(cm1-{NO:02d}차시) 레이드용{"_교사용" if TEACHER else ""}_v1'
with sync_playwright() as p:
    b = p.chromium.launch(); pg = b.new_page(); pg.set_content(doc); pg.wait_for_timeout(300)
    res = pg.evaluate(f'(() => {{ const HD = {json.dumps(page_tpl)}; const FIRST = {json.dumps(goal + review_html)}; const NO = {NO}; return {JS.strip()} }})()')
    pg.pdf(path=os.path.join(OUT, name + '.pdf'), format='A4', print_background=True, prefer_css_page_size=True)
    open(os.path.join(OUT, name + '.html'), 'w', encoding='utf8').write(pg.content())
    b.close()
if not TEACHER: json.dump(res['cells'], open(os.path.join(OUT, f'cm1-{NO:02d}-crops.json'), 'w'), ensure_ascii=False, indent=1)
print(f'cm1-{NO:02d} {"교사용" if TEACHER else "학생용"} · {res["pages"]}쪽 · 단 아래끝 {res["bottoms"]} · 너무 긴 칸 {res["tooTall"] or "없음"}')
