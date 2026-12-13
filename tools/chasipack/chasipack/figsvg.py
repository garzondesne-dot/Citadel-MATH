"""문항 그림(fig) → SVG / HTML. 문항 JSON 의 fig 꼴 10가지를 그린다.

geo · plane · line · graph · hist · box · scatter · table · stemleaf (+ 목록이면 여러 장).
그림이 있는 문항은 학습지 · 앱 화면에 같은 그림이 나가야 하므로(V21) 판 0 그림을 학습지에 그린다.
"""
from __future__ import annotations

import html
import math
import re
from fractions import Fraction

DIRS = {"n": (0, -1), "s": (0, 1), "e": (1, 0), "w": (-1, 0), "ne": (.8, -.8), "nw": (-.8, -.8),
        "se": (.8, .8), "sw": (-.8, .8), "o": (0, 0)}


def num(s) -> float:
    s = str(s).replace("−", "-").strip()
    try:
        if "/" in s:
            return float(Fraction(s))
        return float(s)
    except Exception:
        return 0.0


def esc(s) -> str:
    return html.escape(str(s))


def _label(name: str) -> str:
    n = name.lstrip("~_")
    n = n.rstrip("_")
    return n.replace("_", " ")


def geo(f: dict) -> str:
    pts = {k: (num(v[0]), num(v[1]), (v[2] if len(v) > 2 else "o")) for k, v in f.get("pts", {}).items()}
    if not pts:
        return ""
    xs = [p[0] for p in pts.values()]
    ys = [p[1] for p in pts.values()]
    for el in f.get("elems", []):   # 원(cir)은 반지름만큼 넓혀 잡음(12-14 M3 30방: 원이 그림 틀에서 잘림)
        nm = el[1].split("-")
        if el[0] == "cir" and len(nm) == 2 and nm[0] in pts and nm[1] in pts:
            (ox, oy, _), (ax, ay, _) = pts[nm[0]], pts[nm[1]]
            r = math.hypot(ax - ox, ay - oy)
            xs += [ox - r, ox + r]
            ys += [oy - r, oy + r]
    minx, maxx, miny, maxy = min(xs), max(xs), min(ys), max(ys)
    w = max(maxx - minx, 1e-6)
    h = max(maxy - miny, 1e-6)
    big = "크게" in (f.get("flags") or [])
    W = 300 if big else 230
    sc = min(W / w, (W * .75) / h) if h > 0 else W / w
    sc = min(sc, 60)
    pad = 26
    VW, VH = w * sc + 2 * pad, h * sc + 2 * pad

    def P(name):
        x, y, _ = pts[name]
        return pad + (x - minx) * sc, pad + (maxy - y) * sc

    out = []
    for el in f.get("elems", []):
        kind, spec = el[0], el[1]
        names = spec.split("-")
        try:
            if kind in ("seg", "dash", "tick") and len(names) == 2:
                (x1, y1), (x2, y2) = P(names[0]), P(names[1])
                da = ' stroke-dasharray="4 3"' if kind == "dash" else ""
                if kind == "tick":
                    mx, my = (x1 + x2) / 2, (y1 + y2) / 2
                    dx, dy = x2 - x1, y2 - y1
                    L = math.hypot(dx, dy) or 1
                    nx, ny = -dy / L * 5, dx / L * 5
                    out.append(f'<line x1="{mx-nx:.1f}" y1="{my-ny:.1f}" x2="{mx+nx:.1f}" y2="{my+ny:.1f}" stroke="#222" stroke-width="1.2"/>')
                else:
                    out.append(f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="#222" stroke-width="1.4"{da}/>')
            elif kind in ("line", "ray") and len(names) == 2:
                (x1, y1), (x2, y2) = P(names[0]), P(names[1])
                dx, dy = x2 - x1, y2 - y1
                L = math.hypot(dx, dy) or 1
                ext = 18
                sx, sy = (x1 - dx / L * ext, y1 - dy / L * ext) if kind == "line" else (x1, y1)
                ex, ey = x2 + dx / L * ext, y2 + dy / L * ext
                out.append(f'<line x1="{sx:.1f}" y1="{sy:.1f}" x2="{ex:.1f}" y2="{ey:.1f}" stroke="#222" stroke-width="1.4"/>')
            elif kind == "ang" and len(names) == 3:
                (ax, ay), (ox, oy), (bx, by) = P(names[0]), P(names[1]), P(names[2])
                r = 14
                a1 = math.atan2(ay - oy, ax - ox)
                a2 = math.atan2(by - oy, bx - ox)
                d = (a2 - a1) % (2 * math.pi)
                if d > math.pi:
                    a1, a2 = a2, a1
                    d = 2 * math.pi - d
                x1, y1 = ox + r * math.cos(a1), oy + r * math.sin(a1)
                x2, y2 = ox + r * math.cos(a2), oy + r * math.sin(a2)
                out.append(f'<path d="M{x1:.1f},{y1:.1f} A{r},{r} 0 0 1 {x2:.1f},{y2:.1f}" fill="none" stroke="#c0392b" stroke-width="1.2"/>')
            elif kind == "arc" and len(names) == 3:
                (ox, oy), (ax, ay), (bx, by) = P(names[0]), P(names[1]), P(names[2])
                r = math.hypot(ax - ox, ay - oy)
                out.append(f'<path d="M{ax:.1f},{ay:.1f} A{r:.1f},{r:.1f} 0 0 1 {bx:.1f},{by:.1f}" fill="none" stroke="#222" stroke-width="1.2"/>')
            elif kind == "cir" and len(names) == 2:
                (ox, oy), (ax, ay) = P(names[0]), P(names[1])
                r = math.hypot(ax - ox, ay - oy)
                out.append(f'<circle cx="{ox:.1f}" cy="{oy:.1f}" r="{r:.1f}" fill="none" stroke="#222" stroke-width="1.4"/>')
        except KeyError:
            continue
    no_dot = "점없음" in (f.get("flags") or [])
    for name, (x, y, d) in pts.items():
        if name.startswith("_"):
            continue
        px, py = P(name)
        if not name.startswith("~") and not no_dot:
            out.append(f'<circle cx="{px:.1f}" cy="{py:.1f}" r="2" fill="#222"/>')
        dx, dy = DIRS.get(d, (0, 0))
        tx, ty = px + dx * 11, py + dy * 11 + 4
        out.append(f'<text x="{tx:.1f}" y="{ty:.1f}" font-size="12" text-anchor="middle">{esc(_label(name))}</text>')
    cap = f'<div class="figcap">{esc(f.get("cap", ""))}</div>' if f.get("cap") else ""
    return (f'<div class="fig"><svg viewBox="0 0 {VW:.0f} {VH:.0f}" width="{VW:.0f}" height="{VH:.0f}">'
            + "".join(out) + "</svg>" + cap + "</div>")


def _axes(xlo, xhi, ylo, yhi, W=260, H=190, xlab="", ylab="", xt=None, yt=None, grid=True):
    pad_l, pad_b, pad_t, pad_r = 34, 28, 14, 14
    def X(x): return pad_l + (x - xlo) / (xhi - xlo or 1) * (W - pad_l - pad_r)
    def Y(y): return H - pad_b - (y - ylo) / (yhi - ylo or 1) * (H - pad_b - pad_t)
    o = []
    if grid and xt:
        v = xlo
        while v <= xhi + 1e-9:
            o.append(f'<line x1="{X(v):.1f}" y1="{Y(ylo):.1f}" x2="{X(v):.1f}" y2="{Y(yhi):.1f}" stroke="#ddd"/>')
            o.append(f'<text x="{X(v):.1f}" y="{Y(ylo)+13:.1f}" font-size="9" text-anchor="middle">{v:g}</text>')
            v += xt
    if grid and yt:
        v = ylo
        while v <= yhi + 1e-9:
            o.append(f'<line x1="{X(xlo):.1f}" y1="{Y(v):.1f}" x2="{X(xhi):.1f}" y2="{Y(v):.1f}" stroke="#ddd"/>')
            o.append(f'<text x="{X(xlo)-4:.1f}" y="{Y(v)+3:.1f}" font-size="9" text-anchor="end">{v:g}</text>')
            v += yt
    o.append(f'<line x1="{X(xlo):.1f}" y1="{Y(ylo):.1f}" x2="{X(xhi):.1f}" y2="{Y(ylo):.1f}" stroke="#222"/>')
    o.append(f'<line x1="{X(xlo):.1f}" y1="{Y(ylo):.1f}" x2="{X(xlo):.1f}" y2="{Y(yhi):.1f}" stroke="#222"/>')
    if xlab:
        o.append(f'<text x="{W-pad_r:.1f}" y="{H-2:.1f}" font-size="9" text-anchor="end">{esc(xlab)}</text>')
    if ylab:
        o.append(f'<text x="{pad_l-30:.1f}" y="{pad_t-3:.1f}" font-size="9">{esc(ylab)}</text>')
    return o, X, Y


def plane(f: dict) -> str:
    """좌표평면: 점(A:2,4 · ㉠:1,2) + 곡선(y=2*x · y=-x/2 · y=6/x) + 눈금 숫자(12-13 학생 검증: 축 숫자 · 그래프 빠짐)."""
    raw_pts = dict(f.get("pts", {}))
    curves = []
    for tok in f.get("curves", []) or []:
        m_ = re.match(r"^(.+?):(-?[\d./]+),(-?[\d./]+)$", tok)
        if m_:
            raw_pts[m_.group(1)] = [m_.group(2), m_.group(3)]
        elif tok.replace(" ", "").startswith("y="):
            curves.append(tok.replace(" ", "")[2:])
    pts = {k: (num(v[0]), num(v[1])) for k, v in raw_pts.items()}
    m = max([5] + [abs(c) for p in pts.values() for c in p]) + 1
    m = int(m) if m == int(m) else int(m) + 1
    W = 220
    def T(v): return W / 2 + v * (W / 2 - 10) / m
    o = []
    step = 1 if m <= 8 else 2
    for i in range(-int(m), int(m) + 1):
        o.append(f'<line x1="{T(i):.1f}" y1="0" x2="{T(i):.1f}" y2="{W}" stroke="#e5e5e5"/>')
        o.append(f'<line x1="0" y1="{T(i):.1f}" x2="{W}" y2="{T(i):.1f}" stroke="#e5e5e5"/>')
    o.append(f'<line x1="0" y1="{W/2}" x2="{W}" y2="{W/2}" stroke="#222"/><line x1="{W/2}" y1="0" x2="{W/2}" y2="{W}" stroke="#222"/>')
    for i in range(-int(m) + 1, int(m)):
        if i and i % step == 0:
            o.append(f'<text x="{T(i):.1f}" y="{W/2+9:.1f}" font-size="7" text-anchor="middle" fill="#555">{i}</text>')
            o.append(f'<text x="{W/2-3:.1f}" y="{T(-i)+2.5:.1f}" font-size="7" text-anchor="end" fill="#555">{i}</text>')
    o.append(f'<text x="{W-8}" y="{W/2-4}" font-size="10">x</text><text x="{W/2+4}" y="10" font-size="10">y</text><text x="{W/2-10}" y="{W/2+12}" font-size="9">O</text>')
    for ex in curves:
        py = re.sub(r"(?<=[\d)])x", "*x", ex.replace("−", "-").replace("^", "**"))
        if not re.fullmatch(r"[-+*/().\dx ]+", py):
            continue
        segs, cur = [], []
        n = 400
        for j in range(n + 1):
            x = -m + 2 * m * j / n
            try:
                y = eval(py, {"__builtins__": {}}, {"x": x})
            except ZeroDivisionError:
                y = None
            if y is None or abs(y) > m:
                if len(cur) > 1:
                    segs.append(cur)
                cur = []
                continue
            cur.append(f"{T(x):.1f},{T(-y):.1f}")
        if len(cur) > 1:
            segs.append(cur)
        for sg in segs:
            o.append(f'<polyline points="{" ".join(sg)}" fill="none" stroke="#2c6fb7" stroke-width="1.6"/>')
    for k, (x, y) in pts.items():
        o.append(f'<circle cx="{T(x):.1f}" cy="{T(-y):.1f}" r="2.5" fill="#222"/><text x="{T(x)+4:.1f}" y="{T(-y)-4:.1f}" font-size="11">{esc(k)}</text>')
    cap = f'<div class="figcap">{esc(f["cap"])}</div>' if f.get("cap") else ""
    return f'<div class="fig"><svg viewBox="0 0 {W} {W}" width="{W}" height="{W}">' + "".join(o) + "</svg>" + cap + "</div>"


def line(f: dict) -> str:
    pts = {k: num(v[0]) for k, v in f.get("pts", {}).items()}
    m = max([4] + [abs(v) for v in pts.values()]) + 1
    W, H = 320, 50
    def X(v): return W / 2 + v * (W / 2 - 14) / m
    o = [f'<line x1="6" y1="28" x2="{W-6}" y2="28" stroke="#222"/>']
    for i in range(-int(m), int(m) + 1):
        o.append(f'<line x1="{X(i):.1f}" y1="24" x2="{X(i):.1f}" y2="32" stroke="#222"/><text x="{X(i):.1f}" y="45" font-size="9" text-anchor="middle">{i}</text>')
    for k, v in pts.items():
        o.append(f'<circle cx="{X(v):.1f}" cy="28" r="3" fill="#c0392b"/><text x="{X(v):.1f}" y="16" font-size="11" text-anchor="middle">{esc(k)}</text>')
    return f'<div class="fig"><svg viewBox="0 0 {W} {H}" width="{W}" height="{H}">' + "".join(o) + "</svg></div>"


def graph(f: dict) -> str:
    xm, ym = num(f.get("xmax", 5)), num(f.get("ymax", 5))
    o, X, Y = _axes(0, xm, 0, ym, xlab=f.get("xlab", ""), ylab=f.get("ylab", ""), xt=1 if xm <= 12 else None, yt=1 if ym <= 12 else None)
    ps = [(num(a), num(b)) for a, b in f.get("pts", [])]
    if ps:
        o.append('<polyline points="' + " ".join(f"{X(a):.1f},{Y(b):.1f}" for a, b in ps) + '" fill="none" stroke="#2c6fb7" stroke-width="2"/>')
    t = f'<div class="figcap">{esc(f.get("name", ""))} {esc(f.get("title", ""))}</div>'
    return '<div class="fig"><svg viewBox="0 0 260 190" width="260" height="190">' + "".join(o) + "</svg>" + t + "</div>"


def hist(f: dict) -> str:
    fr = [num(x) for x in f.get("freqs", [])]
    x0, w, ym, tk = num(f.get("x0")), num(f.get("w", 1)), num(f.get("ymax", 10)), num(f.get("tick", 1)) or 1
    xhi = x0 + w * len(fr)
    o, X, Y = _axes(x0, xhi, 0, ym, xlab=f.get("xlab", ""), ylab=f.get("ylab", ""), xt=w, yt=tk)
    for i, v in enumerate(fr):
        a, b = x0 + i * w, x0 + (i + 1) * w
        o.append(f'<rect x="{X(a):.1f}" y="{Y(v):.1f}" width="{X(b)-X(a):.1f}" height="{Y(0)-Y(v):.1f}" fill="#cfe0f3" stroke="#222"/>')
    return f'<div class="fig"><svg viewBox="0 0 260 190" width="260" height="190">' + "".join(o) + f'</svg><div class="figcap">{esc(f.get("cap",""))}</div></div>'


def box(f: dict) -> str:
    lo, hi, tk = num(f.get("lo")), num(f.get("hi")), num(f.get("tick", 1)) or 1
    ser = f.get("series", [])
    H = 40 + 36 * len(ser)
    W = 300
    def X(v): return 60 + (v - lo) / (hi - lo or 1) * (W - 80)
    o = []
    v = lo
    while v <= hi + 1e-9:
        o.append(f'<line x1="{X(v):.1f}" y1="10" x2="{X(v):.1f}" y2="{H-22}" stroke="#eee"/><text x="{X(v):.1f}" y="{H-8}" font-size="9" text-anchor="middle">{v:g}</text>')
        v += tk
    for i, s in enumerate(ser):
        a, q1, m, q3, b = [num(x) for x in s["five"]]
        y = 26 + i * 36
        o.append(f'<text x="4" y="{y+4}" font-size="10">{esc(s.get("name",""))}</text>')
        o.append(f'<line x1="{X(a):.1f}" y1="{y}" x2="{X(q1):.1f}" y2="{y}" stroke="#222"/><line x1="{X(q3):.1f}" y1="{y}" x2="{X(b):.1f}" y2="{y}" stroke="#222"/>')
        o.append(f'<rect x="{X(q1):.1f}" y="{y-10}" width="{X(q3)-X(q1):.1f}" height="20" fill="#cfe0f3" stroke="#222"/>')
        o.append(f'<line x1="{X(m):.1f}" y1="{y-10}" x2="{X(m):.1f}" y2="{y+10}" stroke="#222" stroke-width="2"/>')
        for e in (a, b):
            o.append(f'<line x1="{X(e):.1f}" y1="{y-6}" x2="{X(e):.1f}" y2="{y+6}" stroke="#222"/>')
    return f'<div class="fig"><svg viewBox="0 0 {W} {H}" width="{W}" height="{H}">' + "".join(o) + f'</svg><div class="figcap">{esc(f.get("cap",""))}</div></div>'


def scatter(f: dict) -> str:
    xlo, xhi, ylo, yhi = (num(f.get(k)) for k in ("xlo", "xhi", "ylo", "yhi"))
    o, X, Y = _axes(xlo, xhi, ylo, yhi, xlab=f.get("xlab", ""), ylab=f.get("ylab", ""), xt=num(f.get("xtick", 1)) or None, yt=num(f.get("ytick", 1)) or None)
    for a, b in f.get("pts", []):
        o.append(f'<circle cx="{X(num(a)):.1f}" cy="{Y(num(b)):.1f}" r="2.6" fill="#222"/>')
    return f'<div class="fig"><svg viewBox="0 0 260 190" width="260" height="190">' + "".join(o) + f'</svg><div class="figcap">{esc(f.get("cap",""))}</div></div>'


def table(f: dict) -> str:
    h = "".join(f"<th>{esc(x)}</th>" for x in f.get("head", []))
    rows = "".join("<tr>" + "".join(f"<td>{esc(c)}</td>" for c in r) + "</tr>" for r in f.get("rows", []))
    cap = f'<div class="figcap">{esc(f.get("cap",""))}</div>' if f.get("cap") else ""
    return f'<div class="fig">{cap}<table class="ftab"><tr>{h}</tr>{rows}</table></div>'


def nline(f: dict) -> str:
    """부등식 수직선: 「캡션 · 최소,최대 · >4 ≤5 …」 → 조건마다 반직선(○ 빠짐 · ● 포함). 12-13 M2 학생 검증(그림 못 그림)."""
    parts = [x.strip() for x in str(f.get("raw", "")).split(" · ")]
    try:
        lo, hi = [num(x.replace("−", "-")) for x in parts[1].split(",")]
    except Exception:
        return f'<div class="fig figmiss">{esc(f.get("raw", ""))}</div>'
    conds = re.findall(r"(>=|<=|≥|≤|>|<)\s*(-?[\d./]+)", (parts[2] if len(parts) > 2 else "").replace("−", "-"))
    W, H = 320, 34 + 12 * max(1, len(conds))
    def X(v): return 14 + (v - lo) * (W - 28) / (hi - lo)
    base = H - 18
    o = [f'<line x1="6" y1="{base}" x2="{W-6}" y2="{base}" stroke="#222"/><path d="M{W-6},{base} l-6,-3 v6 z" fill="#222"/>']
    for i in range(int(lo), int(hi) + 1):
        o.append(f'<line x1="{X(i):.1f}" y1="{base-4}" x2="{X(i):.1f}" y2="{base+4}" stroke="#222"/><text x="{X(i):.1f}" y="{base+15}" font-size="9" text-anchor="middle">{i}</text>')
    for n, (op, v) in enumerate(conds):
        a = num(v); y = base - 10 - 12 * n
        closed = op in ("≥", "≤", ">=", "<=")
        x2 = X(hi) if op in (">", "≥", ">=") else X(lo)
        o.append(f'<line x1="{X(a):.1f}" y1="{base}" x2="{X(a):.1f}" y2="{y}" stroke="#2c6fb7"/>'
                 f'<line x1="{X(a):.1f}" y1="{y}" x2="{x2:.1f}" y2="{y}" stroke="#2c6fb7" stroke-width="2"/>'
                 f'<circle cx="{X(a):.1f}" cy="{y}" r="3.2" fill="{"#2c6fb7" if closed else "#fff"}" stroke="#2c6fb7" stroke-width="1.4"/>')
    cap = f'<div class="figcap">{esc(parts[0])}</div>' if parts and parts[0] else ""
    return f'<div class="fig"><svg viewBox="0 0 {W} {H}" width="{W}" height="{H}">' + "".join(o) + "</svg>" + cap + "</div>"


KINDS = {"nline": nline, "geo": geo, "plane": plane, "line": line, "graph": graph, "hist": hist, "box": box,
         "scatter": scatter, "table": table, "stemleaf": table}


def render(fig) -> str:
    if not fig:
        return ""
    figs = fig if isinstance(fig, list) else [fig]
    out = []
    for f in figs:
        fn = KINDS.get(f.get("kind"))
        out.append(fn(f) if fn else f'<div class="fig figmiss">[그림 꼴 {esc(f.get("kind"))} 못 그림]</div>')
    return '<div class="figs">' + "".join(out) + "</div>"
