#!/usr/bin/env python3
"""Hero sprite sheet audit (read-only). usage: python3 -I audit.py <repo> <outdir>"""
import sys, os, json, re, glob
import numpy as np
from PIL import Image
from scipy import ndimage as ndi

REPO, OUT = sys.argv[1], sys.argv[2]
ART = f'{REPO}/public/art/heroes'
CW, CH, COLS, ROWS, BASE = 256, 144, 4, 12, 8
FEET = CH - 1 - BASE  # 135
ANIM = {'idle': [0, 4], 'walk': [1, 4], 'attack': [2, 4], 'hit': [3, 1], 'win': [4, 2], 'fall': [5, 2], 'heal': [6, 2],
        'portal': [7, 4], 'sit': [8, 2], 'healed': [9, 2], 'think': [10, 2], 'pant': [11, 2]}
ROWNAME = {v[0]: k for k, v in ANIM.items()}
EXPECTED_ROWS = {'hit', 'fall', 'portal', 'sit', 'pant'}
S8 = np.ones((3, 3), bool)

# ---------- referenced sheets ----------
hd = json.load(open(f'{REPO}/src/model/hero-data.json'))
heroes = {h['id']: (h['name'], h['sprite']) for h in hd['heroes']}
hero_ts = open(f'{REPO}/src/model/hero.ts', encoding='utf8').read()
AWK_HAVE = [int(x) for x in re.search(r'AWK_HAVE = \[([^\]]+)\]', hero_ts).group(1).split(',')]
AWK_VER = dict(re.findall(r"(\w+): '(v\d+)'", re.search(r'AWK_VER[^=]*= \{([^}]*)\}', hero_ts).group(1)))
key = lambda s: re.match(r'^hero-(.+?)-v\d+[a-z]?\.webp$', s).group(1)
idmap = json.load(open(f'{REPO}/src/ui/idle8-hd-map.json'))
sheets = []  # (hero_id, name, variant, file)
for i, (nm, sp) in sorted(heroes.items()):
    sheets.append((i, nm, 'base', sp))
sheets.append((0, '로안', 'awk', 'hero-blond-v7.webp'))  # AWK_ART[0]
for i in AWK_HAVE:
    k = key(heroes[i][1]); sheets.append((i, heroes[i][0], 'awk', f'hero-{k}-awk-{AWK_VER.get(k, "v9")}.webp'))
used = set()
for s in sheets: used.add(s[3])
strips = []
for (i, nm, var, f) in sheets:
    if f in idmap: strips.append((i, nm, var, idmap[f])); used.add(idmap[f])
used.add('hero-dknight-idle8-glow-v8c.webp')
allf = sorted(os.path.basename(p) for p in glob.glob(f'{ART}/*.webp'))
missing = [f for f in used if f not in allf]

# ---------- measurement ----------
def qbins(rgb):  # 4-bit/channel bins
    return (rgb[:, 0] >> 5).astype(np.int32) * 64 + (rgb[:, 1] >> 5) * 8 + (rgb[:, 2] >> 5)

def measure(cell):
    a = cell[..., 3]
    op = a > 128
    if (a > 0).sum() < 30:
        return None
    lab, n = ndi.label(ndi.binary_dilation(op, S8, iterations=2), S8)
    areas = ndi.sum(op, lab, range(1, n + 1))
    bi = int(np.argmax(areas)) + 1; body = op & (lab == bi)
    ys, xs = np.where(body)
    top, bot, l, r = int(ys.min()), int(ys.max()), int(xs.min()), int(xs.max())
    ay, ax = np.where(op)
    h = bot - top + 1
    # legs centre = bottom 30% of body
    lm = body[bot - int(h * 0.3):bot + 1]; lx = np.where(lm)[1]
    # head width = widest row in top 22% of body
    hm = body[top:top + max(1, int(h * 0.22))]; headw = int(max((np.ptp(np.where(rw)[0]) + 1) if rw.any() else 0 for rw in hm))
    semi = ((a > 0) & (a < 255)).sum() / max(1, (a > 0).sum())
    rgb = cell[body][:, :3]
    b = qbins(rgb); hist = np.bincount(b, minlength=512).astype(np.float32); hist /= hist.sum()
    uniq = len(np.unique(cell[a == 255][:, :3].view([('', np.uint8)] * 3)))
    return dict(top=top, bot=bot, h=h, l=l, r=r, w=r - l + 1, cx=float(xs.mean()), legx=float(lx.mean()), area=int(body.sum()), tot=int(op.sum()),
                atop=int(ay.min()), abot=int(ay.max()), al=int(ax.min()), ar=int(ax.max()), headw=headw, semi=float(semi), ncol=int(uniq),
                clip_b=bool(op[-1].any()), clip_t=bool(op[0].any()), clip_l=bool(op[:, 0].any()), clip_r=bool(op[:, -1].any()),
                bodyclip=bool(body[-1].any() or body[0].any() or body[:, 0].any() or body[:, -1].any()), _hist=hist, _body=body)

def top_colors(cell, body, n=5):
    rgb = cell[body][:, :3]; b = qbins(rgb); c = np.bincount(b, minlength=512); idx = np.argsort(c)[::-1][:n]
    return ['#%02x%02x%02x' % ((i >> 6) * 32 + 16, ((i >> 3) & 7) * 32 + 16, (i & 7) * 32 + 16) + f':{c[i] / c.sum():.0%}' for i in idx if c[i]]

def pixscale(img):
    """effective art-pixel size: best k in 1..4 where nearest-downscale+upscale reproduces opaque pixels (mean abs err)"""
    a = img[..., 3] == 255; res = {}
    rgb = img[..., :3].astype(np.int16)
    for k in (1, 2, 3, 4):
        best = 1e9
        for py in range(k):
            for px in range(k):
                sub = rgb[py::k, px::k]
                up = np.repeat(np.repeat(sub, k, 0), k, 1)[:rgb.shape[0] - py, :rgb.shape[1] - px]
                H, W = up.shape[:2]; m = a[py:py + H, px:px + W]
                err = np.abs(up - rgb[py:py + H, px:px + W]).mean(-1)[m].mean()
                best = min(best, err)
        res[k] = round(float(best), 2)
    return res

def silo(body, size=48):
    ys, xs = np.where(body)
    if not len(ys): return None
    c = body[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
    return np.array(Image.fromarray(c.astype(np.uint8) * 255).resize((size, size), Image.BILINEAR)) > 127

def paldiff(rh, fh):
    bignew = float(fh[(fh > 0.02) & (rh < 0.002)].sum()); lost = float(rh[(rh > 0.04) & (fh < rh * 0.25)].sum()); return bignew, lost

def iou(a, b): return (a & b).sum() / max(1, (a | b).sum())

frames = []; sheetinfo = {}
def run_sheet(i, nm, var, f, kind):
    img = np.array(Image.open(f'{ART}/{f}').convert('RGBA'))
    H, W = img.shape[:2]
    info = dict(hero=i, name=nm, var=var, file=f, kind=kind, size=[W, H])
    PREV = json.load(open(f'{OUT}/out/sheets_prev.json')) if os.path.exists(f'{OUT}/out/sheets_prev.json') else {}
    ps = PREV[f]['pixscale_err'] if f in PREV else pixscale(img); info['pixscale_err'] = ps
    op = img[..., 3] > 0
    info['semi_ratio'] = float(((img[..., 3] > 0) & (img[..., 3] < 255)).sum() / max(1, op.sum()))
    info['ncolors'] = int(len(np.unique(img[img[..., 3] == 255][:, :3].view([('', np.uint8)] * 3))))
    cells = []
    if kind == 'sheet':
        for r in range(ROWS):
            for c in range(COLS):
                cells.append((r, c, img[r * CH:(r + 1) * CH, c * CW:(c + 1) * CW]))
    else:
        for c in range(W // CW): cells.append((0, c, img[:, c * CW:(c + 1) * CW]))
    for r, c, cell in cells:
        m = measure(cell)
        d = dict(hero=i, name=nm, var=var, file=f, kind=kind, row=r, col=c, motion=(ROWNAME[r] if kind == 'sheet' else 'idle8'), empty=m is None, _cell=cell)
        if m: d.update(m); d['colors'] = top_colors(cell, m['_body'])
        frames.append(d)
    sheetinfo[f] = info

for s in sheets: run_sheet(*s, 'sheet')
for s in strips: run_sheet(*s, 'idle8')

# ---------- checks ----------
issues = []
def add(fr, typ, meas, exp, sev, note=''):
    issues.append(dict(hero=fr['hero'], name=fr['name'], var=fr['var'], file=fr['file'], motion=fr['motion'], row=fr['row'], col=fr['col'], type=typ, measured=meas, expected=exp, sev=sev, note=note))

by_file = {}
for fr in frames: by_file.setdefault(fr['file'], []).append(fr)
ref = {}  # (hero,var) -> sheet idle r0c0
for (i, nm, var, f) in sheets:
    r0 = [x for x in by_file[f] if x['row'] == 0 and x['col'] == 0][0]; ref[(i, var)] = r0
SEVROW = lambda m: '⚪' if m in EXPECTED_ROWS else None
DYN = {'attack', 'win'}
for f, L in by_file.items():
    info = sheetinfo[f]; kind = info['kind']
    R = ref[(L[0]['hero'], L[0]['var'])]
    rows = {}
    for fr in L: rows.setdefault(fr['row'], []).append(fr)
    for r, RL in rows.items():
        mot = RL[0]['motion']; nexp = ANIM[mot][1] if kind == 'sheet' else 8
        filled = [x for x in RL if not x['empty']]
        # frame count
        if kind == 'sheet' and len(filled) < nexp:
            for x in RL[:nexp]:
                if x['empty']: add(x, 'e-empty', 'empty', f'{nexp} frames in row', '🔴', 'game plays this cell')
        if kind == 'sheet' and len(filled) > nexp:
            add(RL[nexp], 'e-extra', f'{len(filled)} filled', f'{nexp} used', '⚪', 'extra frames never shown')
        use = [x for x in RL[:nexp] if not x['empty']]
        # duplicates
        for a_ in range(len(use)):
            for b_ in range(a_ + 1, len(use)):
                if np.array_equal(use[a_]['_cell'], use[b_]['_cell']):
                    sev = '⚪' if (kind == 'sheet' and r == 0) else '🟡'
                    add(use[b_], 'e-dup', f'same as col {use[a_]["col"]}', 'different frame', sev, 'idle row 0 is filled by copy (cut_v4) — fallback only' if sev == '⚪' else '')
        # baseline within row
        if use:
            bots = [x['bot'] for x in use]
            if max(bots) - min(bots) > 2 and mot not in ('fall', 'portal'):
                worst = max(use, key=lambda x: abs(x['bot'] - np.median(bots)))
                sev = '⚪' if mot in EXPECTED_ROWS or mot in DYN else ('🔴' if max(bots) - min(bots) > 4 else '🟡')
                add(worst, 'b-row', f'feet {min(bots)}..{max(bots)} (Δ{max(bots) - min(bots)}px · screen Δ{(max(bots) - min(bots)) / 2:.1f})', 'Δ≤2', sev)
        for x in use:
            m = x['motion']
            # baseline vs standard
            if abs(x['bot'] - FEET) > 2 and m not in ('fall', 'portal'):
                sev = '⚪' if m in EXPECTED_ROWS else ('🟡' if m in DYN and x['bot'] < FEET else ('🔴' if abs(x['bot'] - FEET) > 4 else '🟡'))
                add(x, 'b-base', f'feet y={x["bot"]} ({x["bot"] - FEET:+d})', f'y={FEET}', sev, 'jump pose?' if x['bot'] < FEET - 6 else '')
            # height
            dh = x['h'] / R['h'] - 1
            if abs(dh) > 0.08:
                if m in EXPECTED_ROWS: sev = '⚪'
                elif m in DYN: sev = '🟡'
                elif m in ('walk', 'idle', 'idle8') or abs(dh) > 0.15: sev = '🔴'
                else: sev = '🟡'
                add(x, 'a-height', f'h={x["h"]} ({dh:+.0%})', f'idle h={R["h"]}', sev)
            # area
            da = x['area'] / R['area'] - 1
            if abs(da) > 0.20 and m not in EXPECTED_ROWS and abs(dh) <= 0.08:
                add(x, 'c-area', f'area {da:+.0%}', '±20%', '🟡' if m in DYN else '🔴', 'silhouette changed while height same')
            # head width
            dhw = x['headw'] / max(1, R['headw']) - 1
            if abs(dhw) > 0.15 and m in ('idle', 'idle8', 'walk', 'healed', 'think', 'heal'):
                add(x, 'c-head', f'head-row width {x["headw"]} ({dhw:+.0%})', f'idle {R["headw"]}', '🟡', 'heuristic: widest row of top 22% (hat/hair included)')
            # palette drift: share of body pixels in bins that idle barely uses
            newshare, lost = paldiff(R['_hist'], x['_hist']); x['pal_new'] = newshare; x['pal_lost'] = lost
            if (newshare > 0.12 or lost > 0.12) and m not in ('portal',):
                sev = '🔴' if ((newshare > 0.2 or lost > 0.2) and m in ('idle', 'idle8', 'walk', 'healed', 'think', 'sit', 'pant')) else '🟡'
                add(x, 'c-palette', f'big new colors {newshare:.0%}, lost main colors {lost:.0%}', '≤12% each', sev, 'FX colors count too' if m in ('attack', 'heal', 'healed', 'win') else '')
            # clipping
            if x['bodyclip']:
                edges = ''.join(k for k, v in (('T', x['_body'][0].any()), ('B', x['_body'][-1].any()), ('L', x['_body'][:, 0].any()), ('R', x['_body'][:, -1].any())) if v)
                add(x, 'e-clip-body', f'figure (body+attached FX) touches edge {edges}', 'margin', '🔴' if m in ('idle', 'idle8', 'walk', 'sit', 'pant', 'think', 'healed') else '🟡', 'attached FX/weapon may be what is cut' if m in ('attack', 'win', 'heal') else '')
            elif x['clip_b'] or x['clip_t'] or x['clip_l'] or x['clip_r']:
                edges = ''.join(k for k, v in (('T', x['clip_t']), ('B', x['clip_b']), ('L', x['clip_l']), ('R', x['clip_r'])) if v)
                add(x, 'e-clip-fx', f'FX touches edge {edges}', 'margin', '🟡')
            # horizontal centre (legs) vs cell centre
            if m in ('idle', 'idle8', 'walk') and abs(x['legx'] - CW / 2) > 6:
                add(x, 'e-center', f'legs x={x["legx"]:.0f} ({x["legx"] - CW / 2:+.0f})', f'x={CW // 2}', '🟡')
            # facing: compare silhouette with idle & mirrored idle
            if m not in ('portal', 'fall') and x is not R:
                s1, s0 = silo(x['_body']), silo(R['_body'])
                if s1 is not None and s0 is not None:
                    i_n, i_m = iou(s1, s0), iou(s1, s0[:, ::-1]); x['iou'] = float(i_n); x['iou_m'] = float(i_m)
                    if i_m > i_n + 0.08 and m in ('idle', 'idle8', 'walk', 'heal', 'healed', 'think', 'win', 'hit', 'pant', 'sit'):
                        add(x, 'e-facing', f'mirror IoU {i_m:.2f} > IoU {i_n:.2f}', 'faces right like idle', '🔴' if i_m > i_n + 0.15 else '🟡', 'heuristic — check contact sheet')
    # idle drift & loop (idle8 strips)
    if kind == 'idle8':
        use = [x for x in L if not x['empty']]
        lx = [x['legx'] for x in use]
        if max(lx) - min(lx) > 3: add(use[0], 'e-drift', f'legs x range {max(lx) - min(lx):.1f}px', '≤3px', '🔴' if max(lx) - min(lx) > 6 else '🟡')
        hs = [x['h'] for x in use]
        if max(hs) - min(hs) > 6: add(use[int(np.argmin(hs))], 'a-breath', f'h {min(hs)}..{max(hs)}', 'breathing ≤6px', '🟡')
        a0, aN = use[0]['_cell'][..., 3] > 128, use[-1]['_cell'][..., 3] > 128
        steps = [1 - iou(use[j]['_cell'][..., 3] > 128, use[j + 1]['_cell'][..., 3] > 128) for j in range(len(use) - 1)]
        loopd = 1 - iou(aN, a0)
        if loopd > 2 * max(np.median(steps), 0.01) and loopd > 0.06:
            add(use[-1], 'e-loop', f'last→first change {loopd:.0%} vs median step {np.median(steps):.0%}', 'similar', '🟡')
        # idle8 vs sheet idle (switching between breathing strip and other rows)
        S = ref[(L[0]['hero'], L[0]['var'])]; x = use[0]
        dh = x['h'] / S['h'] - 1; db = x['bot'] - S['bot']
        if abs(dh) > 0.05 or abs(db) > 2 or abs(x['legx'] - S['legx']) > 4:
            add(x, 'd-strip-vs-sheet', f'h {x["h"]} vs {S["h"]} ({dh:+.0%}), feet {db:+d}, x {x["legx"] - S["legx"]:+.0f}', 'same as sheet idle', '🔴' if abs(dh) > 0.08 or abs(db) > 4 else '🟡', 'pops when switching breath ↔ walk/attack')
        ns, lo = paldiff(S['_hist'], x['_hist'])
        if ns > 0.12 or lo > 0.12:
            add(x, 'c-strip-palette', f'big new colors {ns:.0%}, lost main colors {lo:.0%} vs sheet idle', '≤12% each', '🔴' if ns > 0.2 or lo > 0.2 else '🟡', 'breathing strip colors differ from sheet')

# cross-hero scale
idle_h = {f: ref[(i, v)]['h'] for (i, nm, v, f) in sheets}
hs = np.array(list(idle_h.values())); med = float(np.median(hs))
for (i, nm, v, f) in sheets:
    R = ref[(i, v)]
    if abs(R['h'] / med - 1) > 0.08:
        add(R, 'd-scale-hero', f'idle h={R["h"]} ({R["h"] / med - 1:+.0%})', f'median {med:.0f}', '🟡' if abs(R['h'] / med - 1) < 0.15 else '🔴')
for (i, nm, v, f) in sheets:
    if v == 'awk' and (i, 'base') in ref:
        A, Bs = ref[(i, 'awk')], ref[(i, 'base')]
        if abs(A['h'] / Bs['h'] - 1) > 0.08 or abs(A['bot'] - Bs['bot']) > 2:
            add(A, 'd-scale-awk', f'awk h={A["h"]} vs base {Bs["h"]} ({A["h"] / Bs["h"] - 1:+.0%}), feet {A["bot"] - Bs["bot"]:+d}', '≈ same', '🟡', 'awakening adds wings/hair — check')

# sheet-level pixel-art quality
for f, info in sheetinfo.items():
    ps = info['pixscale_err']
    fr0 = by_file[f][0]
    if info['semi_ratio'] > 0.03:
        add(dict(fr0, motion='(sheet)', row='-', col='-'), 'e-aa', f'semi-transparent {info["semi_ratio"]:.1%} of visible px', '0% (hard edges)', '🟡')
    if info['ncolors'] > 256:
        add(dict(fr0, motion='(sheet)', row='-', col='-'), 'e-palette-size', f'{info["ncolors"]} colors', '≤64 (spec Resurrect 64)', '🟡')
    if False:
        pass

# ---------- dump ----------
def clean(d): return {k: v for k, v in d.items() if not k.startswith('_')}
json.dump([clean(x) for x in frames], open(f'{OUT}/out/frames.json', 'w'), ensure_ascii=False)
json.dump(issues, open(f'{OUT}/out/issues.json', 'w'), ensure_ascii=False, indent=0)
json.dump(sheetinfo, open(f'{OUT}/out/sheets.json', 'w'), ensure_ascii=False, indent=0)
json.dump(dict(sheets=sheets, strips=strips, used=sorted(used), unused=[f for f in allf if f not in used], missing=missing, idle_median=med), open(f'{OUT}/out/files.json', 'w'), ensure_ascii=False, indent=0)
print('sheets', len(sheets), 'strips', len(strips), 'frames', len(frames), 'nonempty', sum(not x['empty'] for x in frames), 'issues', len(issues), 'unused', len(allf) - len(used), 'missing', missing)
import pickle; pickle.dump({f: [(x['row'], x['col'], x.get('top'), x.get('bot'), x.get('l'), x.get('r')) for x in L] for f, L in by_file.items()}, open(f'{OUT}/out/boxes.pkl', 'wb'))
