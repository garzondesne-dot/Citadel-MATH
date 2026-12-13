"""③ 찍어 내기 — 학습지 · 정답 별책 · 교사용 한 장 HTML (00-3 판형 R1~R7 · B1~B8).

판단은 꼬리표가 한다(그때그때 정하지 않음):
  R4 개념 = 2단 · R5 블록 안 문항이 모두 답만 쓰는 꼬리표 → 2단, 하나라도 [계산][서술] → 1단 + 계산 1개당 22mm
  R6 소레이드 = 1단 표(질문 40% · 나의 풀이 60%) · R7 메모 = 남은 공간 점선 하나
  2단은 세로선 하나 · 1단 풀이 공간에 줄 · 모눈 없음 · 한 블록은 쪽을 넘기지 않음
칸 자르기 글자(W3): 「몬스터 n」 「전시 확인」 「형성평가」 는 학습지에 정확히 한 번씩만 쓴다.
블록마다 흰 1px 표시(⟦b3⟧ ⟦/b3⟧)를 넣어 PDF 에서 쪽 넘김을 검사한다(W1).
"""
from __future__ import annotations

import base64
import html
import io
import os
import json
import re

from . import figsvg, mathfmt, texfmt
from .checks import ANSWER_ONLY, print_text

HERE = os.path.dirname(__file__)
REPO = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
BLANK_RE = re.compile(r"\(\s*[　 ]+\s*\)|□|_{3,}|=\s*$|\(\s*\)")
LVNAME = {"🌱": "기초", "⚔": "표준", "🔥": "도전"}


def esc(s) -> str:
    return html.escape(str(s if s is not None else ""))


def fmt(s: str) -> str:
    """원본 글 → HTML: **굵게** · 순환소수 점(U+0307) · 행렬 [[a, b; c, d]]."""
    t = esc(s)
    mats = []
    t = re.sub(r"\[\[([^\[\]]+)\]\]", lambda m: (mats.append(m.group(1)), f"\x00{len(mats) - 1}\x00")[1], t)
    t = texfmt.html(t)      # 12-13 교과서식 수식(선생님 확인): 분수 쌓기 · 근호 · 소문자 변수 기울임 · 위 첨자 · 연산 양옆 한 칸
    t = re.sub(r"\x00(\d+)\x00", lambda m: f"[[{mats[int(m.group(1))]}]]", t)
    t = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", t)
    t = re.sub(r"(\d)̇", r'<span class="rd">\1</span>', t)
    # 곱셈 기호를 굵은 바른 글꼴로(기울인 x 와 × 가 비슷해 「x × x × x」 를 x 넷으로 읽음 — 12-13 학생 검증 12방)
    t = t.replace("×", '<span class="tm">×</span>')

    def mat(m):
        rows = [r.split(",") for r in m.group(1).split(";")]
        body = "".join("<tr>" + "".join(f"<td>{c.strip()}</td>" for c in r) + "</tr>" for r in rows)
        return f'<span class="mat"><table>{body}</table></span>'
    t = re.sub(r"\[\[([^\[\]]+)\]\]", mat, t)
    return t


def plain(s: str) -> str:
    """W2 비교용: 굵게 표시 · 순환소수 점 · 빈칸 모양을 뺀 글."""
    t = re.sub(r"\*\*(.+?)\*\*", r"\1", str(s or ""))
    t = t.replace("̇", "")
    return t


def mk(n, end=False) -> str:
    return f'<span class="mk">⟦{"/" if end else ""}b{n}⟧</span>'


_sprite_cache: dict = {}


SPRITE_URL = None   # 웹 화면이 넣는 함수: info → 그림 주소


def sprite(info: dict | None, size_mm=15) -> str:
    """몬스터 대기A 칸 한 장(정수 배 · nearest) + 룬 구슬 기호 (DG7)."""
    if not info:
        return ""
    path = os.path.join(REPO, info["src"])
    key = (path, info["row"])
    if SPRITE_URL is not None:          # 웹 화면: 미리 잘라 둔 그림 파일을 씀
        _sprite_cache[key] = SPRITE_URL(info)
    elif not os.path.exists(path):
        return ""
    if key not in _sprite_cache:
        try:
            from PIL import Image
            im = Image.open(path).convert("RGBA")
            c = info["cell"]
            cell = im.crop((0, info["row"] * c, c, info["row"] * c + c))
            k = max(1, 256 // c) if c < 256 else 1
            if k > 1:
                cell = cell.resize((c * k, c * k), Image.NEAREST)
            buf = io.BytesIO()
            cell.save(buf, "PNG", optimize=True)
            _sprite_cache[key] = "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode()
        except Exception:
            _sprite_cache[key] = ""
    uri = _sprite_cache[key]
    if not uri:
        return ""
    hue = f' style="filter:hue-rotate({info["hue"]}deg)"' if info.get("hue") else ""
    rune = ""
    rp = info.get("rune_pos")
    if rp and info.get("rune"):
        x, y, r = rp
        rune = (f'<span class="rune" style="left:{(x - r) * 100:.1f}%;top:{(y - r) * 100:.1f}%;'
                f'width:{2 * r * 100:.1f}%;height:{2 * r * 100:.1f}%;font-size:{max(2.2, 2 * r * size_mm * .62):.1f}mm">{esc(info["rune"])}</span>')
    return f'<span class="spr" style="width:{size_mm}mm;height:{size_mm}mm"><img src="{uri}"{hue}>{rune}</span>'


CSS = """
@font-face{font-family:'PretendardCP';src:{fontreg}local('Pretendard'),local('Pretendard Regular');font-weight:400}
@font-face{font-family:'PretendardCP';src:{fontbold}local('Pretendard Bold'),local('Pretendard-Bold');font-weight:700}
@font-face{font-family:'PretendardCP';src:{fontxbold}local('Pretendard ExtraBold'),local('Pretendard-ExtraBold');font-weight:800}
@font-face{font-family:'CPMath';src:{fontmath}local('DejaVu Sans');unicode-range:U+2200-22FF,U+2190-21FF,U+2150-215F,U+1D00-1DBF,U+2715,U+2016,U+27C2,U+2032-2033}
@font-face{font-family:'CPMathK';src:{fontmathk}local('WenQuanYi Zen Hei');unicode-range:U+3200-32FF,U+2460-24FF,U+6642}
@page{size:A4;margin:11mm 12mm 13mm 12mm;@bottom-center{content:counter(page) " / " counter(pages);font:8pt 'PretendardCP';color:#888}}
*{box-sizing:border-box}
body{font-family:'PretendardCP','Pretendard','CPMath','CPMathK','Noto Color Emoji','Segoe UI Emoji',sans-serif;font-size:10.3pt;line-height:1.55;color:#1c1c1e;margin:0}
.mk{color:#fff;font-size:1px;line-height:0}
.fr{display:inline-flex;flex-direction:column;vertical-align:middle;text-align:center;line-height:1.12;margin:0 .1em;font-size:.94em;position:relative}
.fr>.nu{border-bottom:.08em solid currentColor;padding:0 .18em .04em}
.fr>.de{padding:.04em .18em 0}
.fr>.sl{position:absolute;left:0;top:50%;width:1px;height:1px;overflow:hidden;color:transparent;font-size:1px}
.fr .fr{font-size:.86em}
.sq{white-space:nowrap}.sq>.sqb{display:inline-block;border-top:.07em solid currentColor;padding:.02em .05em 0;margin-left:-.04em;line-height:1.1}
.blk{break-inside:avoid;page-break-inside:avoid;border-top:1.3px solid #222;padding:1.6mm 0 1.4mm;margin:0 0 3.2mm}
.bh{display:flex;align-items:center;gap:2.4mm;font-weight:800;font-size:11.2pt;margin-bottom:1.4mm}
.bh .sub{font-weight:400;font-size:8.6pt;color:#666}
.bh .hp{margin-left:auto;font-weight:700;font-size:8.6pt;color:#a02020}
.instr{font-size:9.6pt;color:#333;margin:0 0 1.2mm}
.two{column-count:2;column-gap:7mm;column-rule:1px solid #9a9a9a}
.two .it{break-inside:avoid;margin:0 0 2.2mm}
.one .it{break-inside:avoid;margin:0 0 1mm}
.it .n{font-weight:700;margin-right:1mm}
.lv{font-size:8pt;color:#555;margin-right:1mm;white-space:nowrap}
.ans{white-space:nowrap;color:#444}
.space{height:22mm}
.space.s2{height:30mm}
.link{font-size:8pt;color:#a02020;white-space:nowrap}
.star{font-size:8pt;font-weight:700;color:#b8860b;margin-right:1mm}
.bonus{font-size:8pt;color:#777;margin-right:1mm}
.head{border-top:2.4px solid #222;padding-top:2mm;margin-bottom:3.6mm}
.head .hl{font-size:8.6pt;color:#666}
.head h1{font-size:15.5pt;margin:.6mm 0 1mm;font-weight:800;line-height:1.3}
.head .meta{font-size:8.4pt;color:#555}
.head .goal{font-size:9.4pt;margin-top:1mm}
.head .name{margin-top:2mm;font-size:9.6pt;display:flex;gap:7mm;justify-content:flex-end}
.head .name span{border-bottom:1px solid #444;min-width:13mm;display:inline-block;text-align:right}
.head .name span.nm{min-width:32mm}
.cc{break-inside:avoid;margin-bottom:2mm}
.cc .t{font-weight:700}
.cc .e{font-size:9.6pt;color:#333}
.cc .ck{font-size:9.4pt;margin-top:.8mm}
table.sr{width:100%;border-collapse:collapse;font-size:9.8pt}
table.sr td{border:1px solid #555;vertical-align:top;padding:1.4mm 2mm}
table.sr td.q{width:40%}
table.sr td.a{width:60%;height:15mm}
table.sr td.ctx{background:#f4f4f4}
.memo{border:1.3px dashed #888;min-height:34mm;padding:1.5mm 2mm;font-size:9pt;color:#777;break-inside:avoid}
.spr{position:relative;display:inline-block;flex:none}
.spr img{width:100%;height:100%;image-rendering:pixelated;object-fit:contain}
.rune{position:absolute;border-radius:50%;display:flex;align-items:center;justify-content:center;color:#07364a;font-weight:800;line-height:1}
.fig{display:inline-block;margin:1mm 2mm 1mm 0;vertical-align:top;text-align:center}
.fig svg{max-width:62mm;height:auto}
.two .fig svg{max-width:52mm}
.figcap{font-size:7.8pt;color:#555}
table.ftab{border-collapse:collapse;font-size:8.6pt;margin:auto}
table.ftab td,table.ftab th{border:1px solid #777;padding:.3mm 1.6mm}
.rd{position:relative;display:inline-block}
.rd::after{content:'';position:absolute;left:50%;top:.05em;width:.2em;height:.2em;margin-left:-.1em;border-radius:50%;background:currentColor}
.mat{display:inline-block;vertical-align:middle;border-left:1.2px solid #222;border-right:1.2px solid #222;border-radius:3px;padding:0 1mm}
.mat table{border-collapse:collapse}.mat td{padding:0 1.4mm;text-align:center}
.oxl .it{margin:0 0 1.6mm}
h2.ab{font-size:13pt;margin:0 0 2mm}
.ak{break-inside:avoid;border-top:1px solid #bbb;padding:1.2mm 0;font-size:9.6pt}
.ak .k{font-weight:700}
.ak .sol{color:#444;font-size:8.8pt}
.tt{width:100%;border-collapse:collapse;font-size:9pt;margin-bottom:3mm}
.tt td,.tt th{border:1px solid #999;padding:.8mm 1.6mm;vertical-align:top;text-align:left}
.ok{color:#1d7a33;font-weight:700}.ng{color:#b00020;font-weight:700}.wn{color:#a66b00;font-weight:700}
"""


# 레이드 판형(선생님 요청 12-13): 한 차시 2쪽 안 · 좌우 2분할(가운데 점선) · 개념은 STEP 네모 칸 · 왼쪽 개념 / 오른쪽 몬스터
RAID_CSS = """
body{font-size:9.5pt;line-height:1.5}
@page{margin:9mm 10mm 11mm 10mm}
.rh{display:grid;grid-template-columns:30mm 1fr 46mm;border:1.4px solid #333;border-radius:2.4mm;overflow:hidden;margin-bottom:1.6mm}
.rh>div{padding:1.4mm 2.4mm}
.rh .sb{background:#24466b;color:#fff;display:flex;flex-direction:column;justify-content:center;font-weight:800;font-size:10.5pt;line-height:1.25}
.rh .sb small{font-weight:400;font-size:7.6pt;opacity:.85}
.rh .tt{text-align:center;border-left:1.2px solid #333;border-right:1.2px solid #333}
.rh .tt h1{font-size:14pt;margin:0;font-weight:800;letter-spacing:.06em;line-height:1.3}
.rh .tt .meta{font-size:7.6pt;color:#555}
.rh .nm{font-size:8.4pt;display:flex;flex-direction:column;justify-content:center;gap:2.2mm}
.rh .nm div{border-bottom:1px solid #999;padding-bottom:.4mm}
.goalr{font-size:9pt;padding:0 1mm 1.2mm;border-bottom:1.6px solid #222;margin-bottom:1.6mm}
.goalr b{color:#24466b}
.rc{border:1.2px solid #b7b7b7;border-radius:2mm;padding:1mm 2.4mm;margin-bottom:2mm;font-size:9pt}
.rc .bh{display:inline-flex;margin:0 2mm 0 0;font-size:9.4pt}
.rc .it{display:inline}
.cols{column-count:2;column-gap:7mm;column-rule:1.2px dashed #9a9a9a;column-fill:auto}
@media screen{.cols{column-fill:balance}}
.cols .blk{border-top:0;padding:0;margin:0 0 2.6mm}
.cols .right{}
.cols .two{column-count:1}
.cols .bh{font-size:10pt;margin-bottom:1mm}
.cols .spr{width:11mm!important;height:11mm!important}
.cols .space{height:11mm}
.pill{display:block;background:#24466b;color:#fff;border-radius:3mm;padding:.8mm 3mm;font-weight:800;font-size:10pt;margin:0 0 1.2mm}
.pill small{font-weight:400;opacity:.85;font-size:8pt;margin-left:1.5mm}
.cbox{border:1.3px solid #333;border-radius:1.6mm;padding:1.6mm 2.4mm;margin-bottom:1.2mm}
.cbox .df{font-size:9.4pt;margin-bottom:.8mm}.cbox .e{font-size:8.8pt;color:#444}.cbox .hint{color:#999;font-size:8.4pt;display:block;min-height:9mm}
.ckr{border:1px dashed #9a9a9a;border-radius:1.6mm;padding:1mm 2mm;font-size:8.8pt;margin-bottom:2.4mm}
.mbox{border:1.2px solid #6b84a3;border-radius:2mm;padding:1.4mm 2.2mm}
table.sr{font-size:9pt}table.sr td.q{width:56%}table.sr td.a{width:44%;height:11mm}
.cols .memo{min-height:24mm}
.cols .fig svg,.cols .two .fig svg{max-width:44mm;max-height:34mm}
.cols .fig{margin:.4mm 1.5mm .4mm 0}
.cols .bh{color:#3d2470}
.cols .mbox .it{margin:0 0 1.2mm}
.oxl .it{margin:0 0 1mm}
.words{display:inline-block;font-size:8.4pt;color:#333;border:1px solid #b9c0cc;padding:.2mm 2.4mm;margin:0 0 1mm}
.cbox .df{font-size:9.4pt;margin-bottom:1mm}.cbox .ex{font-size:8.7pt;color:#333;margin-top:.6mm}.cbox .warn{font-size:8.4pt;color:#8a2f2f;margin-top:.6mm}
.cbox .rl{font-size:9pt;margin:.3mm 0 .3mm 1mm}.cbox .how{font-size:8.7pt;margin-top:.6mm}.cbox .talk{font-size:8.4pt;color:#444;margin-top:.5mm}
.cbox pre{font-family:'DejaVu Sans Mono','Consolas','Courier New',monospace;font-size:7.6pt;line-height:1.25;margin:.8mm 0;white-space:pre;overflow:hidden}
.tw{font-size:7.8pt;color:#c0392b;margin:.6mm 0 0;line-height:1.3}
.tm{font-style:normal;font-weight:700;color:#333}
.demo{font-size:8.6pt;background:#f2f5f9;border-radius:1.4mm;padding:1mm 2mm;margin:0 0 1.4mm}.demo b{color:#24466b}
table.pt{border-collapse:collapse;font-size:8.6pt;margin:.8mm 0}table.pt td{border:1px solid #999;padding:.2mm 2mm;text-align:center}table.pt tr:first-child td,table.pt td:first-child{background:#eef2f7;font-weight:700}
.annex{break-before:page;page-break-before:always}.annexc{display:grid;grid-template-columns:1fr 1fr;gap:6mm;align-items:start}.annexh{font-weight:800;font-size:11pt;color:#7a6a00;border:1.5px solid #d8c96a;border-radius:2mm;padding:1.5mm 3mm;margin-bottom:3mm;background:#fffbe6}
.opt{font-size:7.4pt;color:#7a6a00;border:1px solid #d8c96a;border-radius:1mm;padding:0 1mm;margin-left:1mm;white-space:nowrap;display:inline-block}
.pill.sum{background:#3d6b4f}.sumb div{font-size:9pt;margin:.4mm 0}
"""


TEX_CSS = """
@font-face{font-family:'CPVar';font-style:italic;src:{fontvar}local('Liberation Serif Italic'),local('Times New Roman Italic')}
.v{font-family:'CPVar','Times New Roman',serif;font-style:italic;font-size:1.08em;padding-right:.04em}
sup.e{font-size:.68em;vertical-align:.52em;line-height:0;margin-left:.02em}
"""


def _font_css(font_dir: str | None) -> str:
    # Chromium(Skia)은 CFF(.otf) 글꼴을 Type3 그림 글꼴로 넣음 → 글자 검색 · 인쇄 품질이 나빠짐. TrueType(.ttf)을 먼저.
    def u(name):
        if font_dir:
            for ext in (".ttf", ".otf"):
                p = os.path.join(font_dir, name + ext)
                if os.path.exists(p):
                    return "url('file:///" + os.path.abspath(p).replace("\\", "/").lstrip("/") + "'),"
        return ""
    here = os.path.join(os.path.dirname(os.path.abspath(__file__)), "fonts")
    m = lambda n: "" if not font_dir else "url('file:///" + os.path.join(here, n + ".ttf").replace("\\", "/").lstrip("/") + "'),"
    return ((CSS + TEX_CSS).replace("{fontvar}", m("LiberationSerif-Italic")).replace("{fontreg}", u("Pretendard-Regular")).replace("{fontbold}", u("Pretendard-Bold"))
            .replace("{fontxbold}", u("Pretendard-ExtraBold")).replace("{fontmath}", m("CPMath")).replace("{fontmathk}", m("CPMathK")))


def _page(title: str, body: str, font_dir, extra_css: str = "") -> str:
    return (f'<!DOCTYPE html><html lang="ko"><head><meta charset="utf-8"><title>{esc(title)}</title>'
            f"<style>{_font_css(font_dir)}{extra_css}</style></head><body>{body}</body></html>")


def _has_blank(t: str) -> bool:
    return bool(BLANK_RE.search(t or ""))


def _sub_text(g: dict, s: dict) -> str:
    ws = print_text(s["p"])
    instr = g.get("instr") or ""
    return ws[len(instr):].strip() if instr and ws.startswith(instr) else ws


def _items_html(rows: list[dict], two: bool) -> str:
    """rows: {num, lv, text, fig, tag, extra}"""
    out = []
    for r in rows:
        t = r["text"]
        # □ 가 식 속 자리(「□ 안의 수를 구하시오」 · OX 문장)이면 빈칸이 아님(12-13 M3 학생 검증: 답 칸 · ○/✕ 빠짐)
        bl = _has_blank(t) and not ("□" in t and not re.search(r"\(\s*[　 ]*\s*\)|_{3,}", t) and (r["tag"] == "OX" or re.search(r"(시오|인가|는가)[.?]?\s*$|\?\s*$", t)))
        ans = "" if (bl or r["tag"] in ("OX",) and "( ○" in t) else ' <span class="ans">→ (　　　　　)</span>'
        if r["tag"] == "OX" and not bl and "( ○" not in t:
            ans = ' <span class="ans">( ○ / ✕ )</span>'
        lv = f'<span class="lv">{r["lv"]}</span>' if r.get("lv") else ""
        pre = r.get("pre", "")
        post = r.get("post", "")
        fig = figsvg.render(r.get("fig"))
        space = ""
        if not two and r["tag"] in ("계산", "서술"):
            space = '<div class="space"></div>'
        did = f' data-id="{esc(r["id"])}"' if r.get("id") else ""
        out.append(f'<div class="it"{did}>{pre}<span class="n">{esc(r["num"])}</span>{lv}{fmt(t)}{ans if two or r["tag"] not in ("계산", "서술") else ""}{post}{fig}{space}</div>')
    return f'<div class="{"two" if two else "one"}">' + "".join(out) + "</div>"


def use_def(c: dict) -> bool:
    """개념 빈칸 글(def): 빈칸 답이 숫자 하나뿐인 것(예 계산이 빈칸이 된 것)은 쓰지 않음."""
    d, a = c.get("def"), c.get("def_ans") or []
    if not d or not a or d.count("(") < len(a) or str(d).lstrip().startswith("🖼"):
        return False
    return not all(re.fullmatch(r"[−\-]?[\d.,/ ]+", str(x).strip()) for x in a)


def _def_html(c: dict, printed: list, bno: int) -> str:
    if not use_def(c):
        return ""
    printed.append({"id": c["id"], "text": c["def"], "block": bno})
    return f'<div class="df">{fmt(c["def"])}</div>'


def _defs(c: dict) -> list[dict]:
    """STEP 칸 정의 글: defs(원고 굵은 낱말 정의 문장 여럿) → 없으면 def(한 문장) → 없으면 []."""
    ds = [d for d in (c.get("defs") or []) if d.get("t") and d.get("ans")]
    if ds:
        return ds
    if use_def(c):
        return [{"t": c["def"], "ans": c["def_ans"]}]
    return []


def _fill(t: str, ans: list) -> str:
    it = iter(ans)
    return re.sub(r"\(\s*[　 ]*\s*\)", lambda m: str(next(it, "( )")), t)


def _tree(pre: str):
    """「유리수 ─┬─ 정수 ─┬─ …」 나무 그림 → 「유리수 = 정수(양의 정수 · 0 · 음의 정수) + 정수가 아닌 유리수」 (글꼴 폭과 무관)."""
    if "┬" not in pre or not re.search(r"[가-힣]", pre):
        return None
    nodes = []   # (col, label)
    for line in pre.split("\n"):
        for m in re.finditer(r"([^\s─┬├└│┼][^─┬├└│]*?)(?=\s*(?:─|$))", line):
            lab = m.group(1).strip()
            if lab:
                import unicodedata
                dc = sum(2 if unicodedata.east_asian_width(ch) in "WF" else 1 for ch in line[:m.start(1)])
                nodes.append((dc, lab))
    if not nodes:
        return None
    root = {"l": nodes[0][1], "c": [], "col": nodes[0][0]}
    stack = [root]
    for col, lab in nodes[1:]:
        n = {"l": lab, "c": [], "col": col}
        while len(stack) > 1 and stack[-1]["col"] >= col:
            stack.pop()
        stack[-1]["c"].append(n)
        stack.append(n)
    def f(n):
        return n["l"] + (f"({' · '.join(f(x) for x in n['c'])})" if n["c"] else "")
    return root["l"] + " = " + " + ".join(f(x) for x in root["c"])


def _rules(c: dict) -> list[dict]:
    return [r for r in (c.get("rule") or []) if r.get("t")]


def _step_html(c: dict, printed: list, bno: int) -> str:
    """레이드 학습지 v2 STEP 칸(12-13 선생님 확인): 낱말 상자 → 교과서식 정의 빈칸 → 규칙 줄 → 🔨 방법 → 예 → 함정.
    12-13 학생 검증: 정의 문장이 없는 규칙형 개념(부호 규칙 · 계산 순서)도 규칙 줄(rule)로 혼자 서게 함."""
    ds = _defs(c)
    fit = _FIT[0]
    nr = 6 if fit < 2 else 4 if fit < 4 else 3     # 2쪽 맞추기: 규칙 줄 6 → 4 → 3 (12-13 C2 다시 찍기)
    rs = _rules(c)[:nr]
    out = []
    words = []
    for d in ds + ([] if ds else rs):
        for a in d["ans"]:
            if a not in words:
                words.append(a)
    if any(re.search(r"[가-힣]", w) for w in words):
        out.append(f'<div class="words">낱말 상자 [ {" · ".join(fmt(w) for w in words)} ]</div>')
    body = ""
    how = f'<div class="how">🔨 {fmt(c["howto"])}</div>' if c.get("howto") else ""
    lead = c.get("lead") if c.get("lead") and not str(c["lead"]).lstrip().startswith("⚠") else ""
    if ds:
        body = "".join(f'<div class="df">{fmt(d["t"])}</div>' for d in ds)
        for d in ds:
            printed.append({"id": c["id"], "text": d["t"], "block": bno})
        body += how + "".join(f'<div class="rl">· {fmt(_fill(r["t"], r["ans"]))}</div>' for r in rs)
    elif rs:
        if lead and re.search(r"(라고|이라고|라) 한다\.?$", lead):
            body = f'<div class="df">{fmt(lead)}</div>'
            printed.append({"id": c["id"], "text": lead, "block": bno})
        body += how + "".join(f'<div class="df">{fmt(r["t"])}</div>' for r in rs)
        for r in rs:
            printed.append({"id": c["id"], "text": r["t"], "block": bno})
    elif lead:
        body = f'<div class="df">{fmt(lead)}</div>' + how
        printed.append({"id": c["id"], "text": lead, "block": bno})
    else:
        # 혼자 공부하는 학생에겐 「설명을 듣고」가 소용없음 → 쉽게 말하면 한 줄(12-13 M3 학생 검증 24 · 26방)
        body = (f'<div class="df">💬 {fmt(c["easy"])}</div>' if c.get("easy") else '<div class="hint">✏ 교과서에서 정의를 찾아 한 줄로 정리해요</div>') + how
    if c.get("figs"):
        body += figsvg.render(c["figs"][:2])   # 원고 「🖼 그림」(그래프 · 좌표평면 등) — 12-13 M1 2층 학생 검증
    for pre in (c.get("pre") or [])[:2 if fit < 4 else 1]:
        tr = _tree(pre)
        if tr:
            body += f'<div class="rl">· {fmt(tr)}</div>'
        elif pre.lstrip().startswith("|"):
            rows = [[x.strip().replace("**", "") for x in l.strip().strip("|").split("|")] for l in pre.split("\n") if l.strip()]
            body += '<table class="pt">' + "".join("<tr>" + "".join(f"<td>{fmt(x)}</td>" for x in r) + "</tr>" for r in rows) + "</table>"
        elif pre.count("\n") <= 5 and not re.search(r"[가-힣]", pre.replace("작다", "").replace("크다", "")):
            body += f'<pre>{esc(pre)}</pre>'
    if c.get("talk") and fit < 3:
        body += f'<div class="talk">💬 {fmt(re.sub(r"\s*\(\d+방에서\)", "", c["talk"]))}</div>'
    if c.get("ex"):
        body += f'<div class="ex">예　{fmt(c["ex"])}</div>'
    if c.get("warn"):
        body += f'<div class="warn">⚠ {fmt(c["warn"])}</div>'
    return "".join(out) + f'<div class="cbox">{body}</div>'


def _summary_html(pack: dict) -> str:
    """📝 오늘 정리: 개념마다 제목 : 정의 한 문장(빈칸 채움) 또는 본문 첫 문장."""
    rows = []
    for c in pack.get("concepts", []):
        t0 = str(c["title"]).split(" — ")[0]
        rr = _rules(c)
        ds = _defs(c) or (rr[:4] if rr and all(re.match(r"^[①-⑨]", r["t"]) for r in rr[:4]) else rr[:3])
        if pack.get("fit", 0) >= 2:
            ds = ds[:1]
        parts = [re.split(r"\s*　예\s|\s*예:\s", _fill(d["t"], d["ans"]))[0].strip() for d in ds]
        # 문장 중간에서 끊긴 조각(「…않는」 「…이므로」)은 빼고, 다 빠지면 lead 로(12-13 학생 검증: 오늘 정리 잘림)
        parts = [p for p in parts if re.search(r"(다\.?|[.)」]|=.+|→.+)$", p) and not re.search(r"(이므로|하면|않는|때)$", p)]
        line = " / ".join(parts) if parts else (c.get("lead") or "")
        if str(line).lstrip().startswith("⚠"):
            line = ""
        if line:
            rows.append(f'<div><b>{fmt(t0)}</b> : {fmt(line)}</div>')
    if not rows:
        return ""
    return '<div class="blk" data-k="summary"><div class="pill sum">📝 오늘 정리</div><div class="cbox sumb">' + "".join(rows) + "</div></div>"


def _raid_page(pack: dict, parts: dict, steps: list, printed: list, font_dir) -> str:
    """레이드 학습지 v2 순서: STEP n → 그 개념의 몬스터 → … → 소레이드 · 여유 → 쉼터 OX → 형성평가 → 오늘 정리 → 메모."""
    def kof(bk):
        g = bk.get("g") if isinstance(bk, dict) else None
        if not isinstance(g, dict):
            return []
        ks = []
        for sub in g.get("subs", []):
            for kk in sub["p"].get("k") or []:
                if kk not in ks:
                    ks.append(kk)
        return ks
    flow = parts["flow"]
    pre = [h for k, bk, h in flow if k in ("key", "ox_past")]
    mons = [(kof(bk), k, h) for k, bk, h in flow if k in ("monster", "extra", "soraid")]
    tail = [h for k, bk, h in flow if k in ("shelter",)] + [h for k, bk, h in flow if k == "boss"]
    out, used = list(pre), set()
    cb = next((i + 1 for i, b in enumerate(pack["blocks"]) if b["kind"] == "concept"), 0)
    # 12-13 학생 검증: 몬스터는 번호 순서 그대로, 그 몬스터가 쓰는 개념 STEP 을 모두 먼저(낱말 뜻이 문제보다 앞)
    order = [kid for kid, cid, sh in steps]
    done = []
    def emit(kid):
        j = order.index(kid)
        sh = steps[j][2]
        a = mk(cb) if not done and cb else ""
        done.append(kid)
        z = mk(cb, True) if len(done) == len(steps) and cb else ""
        out.append(f'<div class="blk" data-k="concept">{a}{sh}{z}</div>')
    for i, (ks, k, h) in enumerate(mons):
        if k == "monster":
            for kid in order:
                if kid in ks and kid not in done:
                    for kk in order[:order.index(kid) + 1]:
                        if kk not in done:
                            emit(kk)
            out.append(h); used.add(i)
    for kid in order:
        if kid not in done:
            emit(kid)
    rest = [(k, h) for i, (kk, k, h) in enumerate(mons) if i not in used]
    # 12-14 선생님 결정: 넘치는 방은 소레이드를 뒤에서부터 ⏩ 별지로 빼서 본지 2쪽
    na = pack.get("annex", 0)
    sor = [j for j, (k, h) in enumerate(rest) if k == "soraid"]
    moved = sor[len(sor) - na:] if na else []
    out += [h for j, (k, h) in enumerate(rest) if j not in moved]
    out += tail
    fit = pack.get("fit", 0)
    if fit < 3:
        out.append(_summary_html(pack))
    body = "".join(parts["top"]) + '<div class="cols">' + "".join(out + [h for k, bk, h in parts["end"]]) + "</div>"
    if moved:
        body += ('<div class="annex"><div class="annexh">⏩ 별지 · 시간 남으면 도전해요 — 소레이드</div><div class="annexc">'
                 + "".join(rest[j][1] for j in moved) + "</div></div>")
    return _page(f"{pack['id']} 학습지", body, font_dir, RAID_CSS + FIT_CSS[min(fit, len(FIT_CSS) - 1)]), printed


# 2쪽 맞추기(학습지 전 권 다듬기 12-13): 넘치면 make 가 fit 을 1 씩 올려 다시 찍는다. 3 = 오늘 정리 뺌.
FIT_CSS = [
    "",
    ".cols .memo{min-height:8mm}",
    ".cols .memo{min-height:8mm}.cols .space{height:9mm}",
    ".cols .memo{min-height:8mm}.cols .space{height:8mm}",
    ".cols .memo{min-height:8mm}.cols .space{height:7mm}.demo{font-size:8.2pt}.cbox{font-size:9pt}",
    # 5: 묶음이 단(왼 → 오)을 넘어가도 됨(문항 하나 · 쪽 넘김은 여전히 막음 — W1 이 쪽 넘김을 잡으면 4 로 돌아감)
    ".cols .memo{min-height:8mm}.cols .space{height:7mm}.demo{font-size:8.2pt}.cbox{font-size:9pt}"
    ".cols .blk{break-inside:auto;page-break-inside:auto}.cols .mbox,.cols .demo,.cols .bh{break-inside:avoid}"
    ".cols .blk[data-k^=soraid],.cols .blk[data-k=shelter],.cols .blk[data-k=ox_past],.cols .blk[data-k=boss],.cols table{break-inside:avoid}",
]


LAYOUT = os.environ.get("CHASIPACK_LAYOUT", "raid")   # raid = 2쪽 좌우 2분할(12-13 선생님 채택) · classic = 예전 판형


def worksheet(pack: dict, font_dir=None, layout: str | None = None) -> tuple[str, list[dict]]:
    """학습지 HTML 과 W 검사에 쓸 '찍은 글' 목록."""
    raid = (layout or LAYOUT) == "raid"
    _WARN_SEEN.clear()
    _FIT[0] = pack.get("fit", 0)
    parts: dict[str, list] = {"top": [], "flow": [], "end": []}
    printed = []        # {"id", "text", "block", "label"}
    blocks_html = []
    steps = []          # 레이드 v2: (개념 id, cid, STEP html) → 그 개념의 몬스터가 바로 뒤에
    bno = 0
    for bk in pack["blocks"]:
        bno += 1
        k = bk["kind"]
        h = ""
        if k == "head":
            goal = "".join(f"<div>{('①②③④⑤⑥⑦⑧⑨⑩'[i] if i < 10 else f'{i + 1}.')} {fmt(g)}</div>" for i, g in enumerate(pack["goal"])) if pack["goal"] else ""
            std = " · ".join(re.sub(r"\]\s.*", "]", s) for s in pack["std"] if s)
            if raid:
                goals = " ".join(f"{('①②③④⑤⑥⑦⑧⑨⑩'[i] if i < 10 else f'{i + 1}.')} {fmt(g)}" for i, g in enumerate(pack["goal"]))
                nos = " · ".join(r.split("-")[-1] for r in pack["rooms"])
                parts["top"].append(
                    f'{mk(bno)}<div class="rh"><div class="sb">{esc(pack["book"].split(" ")[0])}<small>{esc(pack["floor"])}</small></div>'
                    f'<div class="tt"><h1>학 습 과 정 · {esc(nos)}방</h1><div class="meta">{esc(pack["title"])} · {esc(std)} · ⏱ 예상 {pack["est"]:g}분 / {pack["minutes"]}분 · {esc(pack["dungeon"]["name"])}</div></div>'
                    f'<div class="nm"><div>학년 &nbsp; 반 &nbsp; 번</div><div>이름</div></div></div>{mk(bno, True)}'
                    + (f'<div class="goalr"><b>학습목표</b> {goals}</div>' if goals else ""))
                continue
            h = (f'<div class="head">{mk(bno)}<div class="hl">{esc(pack["book"])} · {esc(pack["floor"])}</div>'
                 f'<h1>{esc(" · ".join(pack["rooms"]))} &nbsp;{esc(pack["title"])}</h1>'
                 f'<div class="meta">{esc(std)} · ⏱ 예상 {pack["est"]:g}분 / 수업 {pack["minutes"]}분 · {esc(pack["dungeon"]["name"])}</div>'
                 f'<div class="goal">{goal}</div>'
                 f'<div class="name">학년 <span></span> 반 <span></span> 번 <span></span> 이름 <span class="nm"></span></div>{mk(bno, True)}</div>')
            blocks_html.append(h)
            continue
        if k == "key":
            rows = []
            for i, kk in enumerate(bk["items"], 1):
                p = kk["p"]
                rows.append({"num": f"🔑{i}", "text": p["vers"][0].get("q", ""), "tag": p.get("tag"), "fig": p["vers"][0].get("fig")})
                printed.append({"id": kk["id"], "text": p["vers"][0].get("q", ""), "block": bno})
            two = all(r["tag"] in ANSWER_ONLY for r in rows)
            h = f'<div class="bh">🔑 입장 열쇠 <span class="sub">앞에서 배운 것 꺼내기</span></div>' + _items_html(rows, two)
        elif k == "recall":
            lines = "".join(f'<div class="it">{fmt(l["q"])}</div>' for l in bk["lines"])
            for l in bk["lines"]:
                printed.append({"id": "recall", "text": l["q"], "block": bno})
            h = f'<div class="bh">🔁 전시 확인 <span class="sub">지난 방에서 가져온 것</span></div><div class="one">{lines}</div>'
            if raid:
                parts["top"].append(f'<div class="rc" data-k="recall">{mk(bno)}{h}{mk(bno, True)}</div>')
                continue
        elif k in ("ox_past", "shelter"):
            ttl = "⭕ 지난 방 OX" if k == "ox_past" else "⭕ 쉼터 OX"
            rows = []
            for i, o in enumerate(bk["items"], 1):
                rows.append({"num": f"{i}.", "text": o["t"], "tag": "OX"})
                printed.append({"id": o["id"], "text": o["t"], "block": bno})
            h = f'<div class="bh">{ttl} <span class="sub">맞으면 ○, 틀리면 ✕</span></div><div class="oxl">' + _items_html(rows, True) + "</div>"
            h += _warns_html(bk.get("warns"))
        elif k == "concept":
            cs = []
            for c in bk["concepts"]:
                ck = ""
                if bk.get("show_check") and c.get("check"):
                    ck = f'<div class="ck">✔ 개념 체크 · {fmt(c["check"]["t"])} <span class="ans">( ○ / ✕ )</span></div>'
                    printed.append({"id": c["check"]["id"], "text": c["check"]["t"], "block": bno})
                if raid:
                    n = len(cs) + 1
                    t0, _, t1 = str(c["title"]).partition(" — ")
                    body = _step_html(c, printed, bno)
                    ckin = ck[len('<div class="ck">'):-len("</div>")] if ck else ""
                    cs.append(f'<div class="cc"><div class="pill">STEP {n} {fmt(t0)}{f"<small>{fmt(t1)}</small>" if t1 else ""}</div>'
                              f'{body}' + (f'<div class="ckr">{ckin}</div>' if ck else "") + '</div>')
                    steps.append((c["id"], c.get("cid"), cs[-1]))
                    continue
                cs.append(f'<div class="cc"><div class="t">📘 {fmt(c["title"])}</div>'
                          f'<div class="e">💬 {fmt(c.get("easy", ""))}</div>{ck}</div>')
            if raid:
                continue
            h = '<div class="bh">📘 오늘의 개념</div><div class="two">' + "".join(cs) + "</div>"
        elif k in ("monster", "extra"):
            g = bk["g"]
            rows = []
            for s in g["subs"]:
                t = _sub_text(g, s)
                rows.append({"id": s["p"]["id"], "num": s["label"] or "", "lv": s["p"].get("lv"), "text": t, "tag": s["p"].get("tag"),
                             "fig": s["p"]["vers"][0].get("fig"),
                             "post": ' <span class="opt">⏩ 시간 남으면</span>' if s["p"].get("opt") else ""})
                printed.append({"id": s["p"]["id"], "text": t, "block": bno, "label": g["label"]})
            two = all(r["tag"] in ANSWER_ONLY for r in rows)
            # 같은 그림이 여러 칸에 되풀이되면 묶음 위에 한 번만 그림(쪽 넘김 방지)
            shared = _share_fig(rows)
            instr = f'<div class="instr">{fmt(g["instr"])}</div>' if g.get("instr") else ""
            instr += shared
            kn = f' <span class="sub">{fmt(g["kind_name"])}</span>' if g.get("kind_name") else ""
            dm = g.get("demo")
            demo = ""
            if dm and dm.get("q"):
                demo = f'<div class="demo"><b>따라 하기</b> {fmt(dm["q"])}' + "".join(f"<br>{fmt(a)}" for a in dm.get("a", [])) + "</div>"
                printed.append({"id": f'demo-{g["label"]}', "text": dm["q"], "block": bno})
            body = demo + instr + _items_html(rows, two) + _warns_html(g.get("warns"))
            h = f'<div class="bh">{sprite(g.get("print"))}{fmt(g["title"])}{kn}</div>' + (f'<div class="mbox">{body}</div>' if raid else body)
        elif k == "soraid":
            g = bk["g"]
            p = g["subs"][0]["p"]
            v0 = p["vers"][0]
            trs = [f'<tr><td class="ctx" colspan="2">{fmt(v0.get("ctx", ""))}</td></tr>'] if v0.get("ctx") else []
            printed.append({"id": p["id"], "text": v0.get("ctx", ""), "block": bno, "label": g["label"]})
            for st in v0.get("steps", []):
                t = st.get("ws") or st.get("q", "")   # 고르기 단계: q 는 보기 뺀 글(앱), ws 는 보기까지 든 인쇄 글
                trs.append(f'<tr><td class="q"><b>{esc(st.get("label", ""))}</b> {fmt(t)}</td><td class="a"></td></tr>')
                printed.append({"id": p["id"], "text": t, "block": bno})
            fig = figsvg.render(v0.get("fig"))
            h = (f'<div class="bh">{sprite(g.get("print"))}{fmt(g["title"])} <span class="sub">{"⛰ 단계마다 풀이" if raid else "⛰ 산 · 단계마다 나의 풀이"}</span>'
                 f'<span class="hp">{p.get("lv", "")}</span></div>{fig}<table class="sr">' + "".join(trs) + "</table>")
        elif k == "boss":
            dn = pack["dungeon"]
            rows = []
            fno = {str(b["id"]).rsplit("-", 1)[-1]: i for i, b in enumerate(bk["items"], 1)}
            for i, b in enumerate(bk["items"], 1):
                bb = b["b"]
                t = print_text(bb)
                # 원고의 「보스 F4」(교사용 번호) → 학습지 번호 「형성평가 n번」(12-13 학생 검증 41방)
                t = re.sub(r"보스 (F\d+)", lambda m: f"위 {fno[m.group(1)]}번 문제" if m.group(1) in fno else m.group(0), t)
                star = '<span class="star">⭐필수</span>' if bb.get("must") else ("" if b["hp"] else '<span class="bonus">⭐보너스</span>')
                link = ""
                if b["link_txt"]:   # 「몬스터 n」 글자는 칸 자르기용이라 여기서는 「n번 몬스터」로 씀(W3)
                    lk = re.sub(r"몬스터 (\d+)((?:\(\d+\))*)", lambda m: f"{m.group(1)}번 몬스터 {m.group(2)}".strip(), b["link_txt"])
                    link = f' <span class="link">↩ {esc(lk)}</span>'

                rows.append({"num": f"{i}.", "text": t, "tag": bb.get("tag"), "pre": star, "post": link,
                             "fig": bb["vers"][0].get("fig")})
                printed.append({"id": b["id"], "text": t, "block": bno, "label": "형성평가"})
            two = all(r["tag"] in ANSWER_ONLY for r in rows)
            hp = sum(1 for b in bk["items"] if b["hp"])
            sub = " · ".join(pack["rooms"]) if len(pack["rooms"]) > 1 else ""
            shared = _share_fig(rows)   # 같은 그림 되풀이 → 한 번만(전 권 다듬기: 도형 방이 3~4쪽으로 넘침)
            h = (f'<div class="bh">{sprite(dn.get("boss_print"), 18)}👑 형성평가 · {esc(dn["boss_name"])} '
                 f'<span class="sub">{esc(sub)}</span><span class="hp">체력 {"❤" * hp} {hp}칸</span></div>'
                 + shared + _items_html(rows, two))
        elif k == "memo":
            h = '<div class="memo">✏ 풀이 · 메모</div>'
        dk = k + ("-wave" if isinstance(bk.get("g"), dict) and bk["g"].get("wave") else "")
        one = f'<div class="blk" data-k="{dk}">{mk(bno)}{h}{mk(bno, True)}</div>'
        blocks_html.append(one)
        if raid:
            parts["end" if k == "memo" else "flow"].append((k, bk, one))
    if raid:
        return _raid_page(pack, parts, steps, printed, font_dir)
    return _page(f"{pack['id']} 학습지", "".join(blocks_html), font_dir), printed


def answers(pack: dict, font_dir=None) -> str:
    """정답 별책: 학습지(레이드)에 찍힌 순서 그대로 — 전시 → (STEP → 그 몬스터) … → 소레이드 · 여유 → 쉼터 OX → 형성평가."""
    head = f'<h2 class="ab">정답 · 해설 별책 — {esc(" · ".join(pack["rooms"]))} {esc(pack["title"])}</h2>'
    def row(k, a, sol, extra=""):
        return f'<div class="ak"><span class="k">{k}</span> {fmt(a)} {extra}<div class="sol">{fmt(sol)}</div></div>'
    top, steps, mons, rest, shelter, boss = [], {}, [], [], [], []
    for bk in pack["blocks"]:
        k = bk["kind"]
        if k == "key":
            for i, kk in enumerate(bk["items"], 1):
                v = kk["p"]["vers"][0]
                top.append(row(f"🔑{i}", _show_a(kk["p"], v), v.get("sol", ""), f"<span class='sub'>({kk['id']})</span>"))
        elif k == "recall":
            for l in bk["lines"]:
                a = re.sub(r"^[①②③④⑤]\s*", "", l.get("a") or "") or "원고 참고"
                top.append(row("🔁", a, l["q"], f"<span class='sub'>({esc(l['tag'])})</span>"))
        elif k in ("ox_past", "shelter"):
            nm = "⭕ 지난" if k == "ox_past" else "⭕ 쉼터"
            for i, o in enumerate(bk["items"], 1):
                (top if k == "ox_past" else shelter).append(row(f"{nm} {i}.", "○" if o["a"] else "✕", o.get("why", "")))
        elif k == "concept":
            for i, c in enumerate(bk["concepts"], 1):
                rr = []
                if LAYOUT == "raid":
                    ds = _defs(c) or _rules(c)
                    for d in ds:
                        if d["ans"]:
                            rr.append(row(f"📘 STEP {i} 빈칸", " · ".join(str(x) for x in d["ans"]), d["t"]))
                if bk.get("show_check") and c.get("check"):
                    rr.append(row(f"✔ {c['title']}", "○" if c["check"]["a"] else "✕", c["check"].get("why", "")))
                steps[c["id"]] = rr
        elif k in ("monster", "extra"):
            g = bk["g"]
            rr = []
            for sb in g["subs"]:
                v = sb["p"]["vers"][0]
                rr.append(row(f"{g['label']} {sb['label']}", _show_a(sb["p"], v), v.get("sol", ""),
                              f"<span class='lv'>{sb['p'].get('lv', '')}</span>"))
            ks = []
            for sb in g["subs"]:
                for kk in sb["p"].get("k") or []:
                    if kk not in ks:
                        ks.append(kk)
            (mons if k == "monster" else rest).append((ks, rr))
        elif k == "soraid":
            g = bk["g"]
            v = g["subs"][0]["p"]["vers"][0]
            for st in v.get("steps", []):
                a = st.get("a", "")
                if st.get("mode") == "choice" and str(a).isdigit() and st.get("ch") and int(a) < len(st["ch"]):
                    shown = st.get("ws") or st.get("q", "")
                    a = (("①②③④⑤⑥"[int(a)] + " ") if "①" in shown else "") + st["ch"][int(a)]
                rest.append(([], [row(f"{g['label']} {st.get('label', '')}", str(a), ("💡 " + st["why"]) if st.get("why") else "")]))
        elif k == "boss":
            for i, b in enumerate(bk["items"], 1):
                v = b["b"]["vers"][0]
                lk = f"<span class='link'>← {esc(b['link_txt'])}</span>" if b["link_txt"] else "<span class='link'>개념 확인</span>"
                star = "⭐필수 " if b["b"].get("must") else ("" if b["hp"] else "⭐보너스 ")
                boss.append(row(f"형성평가 {i}. [{b['id'].split('-')[-1]}]", _show_a(b["b"], v), v.get("sol", ""), f"{star}{lk}"))
    order = list(steps)
    done, out = [], [head] + top
    if LAYOUT == "raid":
        for ks, rr in mons:
            for kid in order:
                if kid in ks and kid not in done:
                    for kk in order[:order.index(kid) + 1]:
                        if kk not in done:
                            done.append(kk); out += steps[kk]
            out += rr
        for kk in order:
            if kk not in done:
                out += steps[kk]
    else:
        for kk in order:
            out += steps[kk]
        for ks, rr in mons:
            out += rr
    for ks, rr in rest:
        out += rr
    out += shelter + boss
    return _page(f"{pack['id']} 정답", "".join(out), font_dir)


def _show_a(p: dict, v: dict) -> str:
    a = str(v.get("a", ""))
    if p.get("type") == "choice" and a.isdigit() and v.get("ch") and int(a) < len(v["ch"]):
        shown = print_text(p) if "print_text" in globals() else ""
        if "①" in (shown or "") or "①" in str(v.get("q", "")):
            return f"{'①②③④⑤⑥⑦⑧'[int(a)]} {v['ch'][int(a)]}"
        return str(v["ch"][int(a)])
    if p.get("type") == "ox":
        return "○" if a.upper() in ("O", "TRUE") else "✕"
    return a


def teacher(pack: dict, findings: list[dict], record: dict, font_dir=None) -> str:
    """교사용 한 장: 앞면 = 수업 흐름 · ⏱ · 오개념 / 뒷면 = 만든 기록 · 검사 결과(원칙 6)."""
    rows = []
    for bk in pack["blocks"]:
        k = bk["kind"]
        name = {"head": "머리", "key": "🔑 입장 열쇠", "recall": "🔁 지난 방 확인", "ox_past": "⭕ 지난 방 OX",
                "concept": "📘 개념", "shelter": "⭕ 쉼터 OX", "boss": "👑 보스", "memo": "✏ 메모"}.get(k)
        if k in ("monster", "extra", "soraid"):
            g = bk["g"]
            name = g["title"]
            det = " · ".join(f"{s['label']}{s['p'].get('lv', '')}{s['p']['id'].split('-')[-1]}" for s in g["subs"])
            mins = sum(float(s["p"].get("min") or 0) for s in g["subs"])
            rows.append(f"<tr><td>{esc(name)}</td><td>{esc(det)}</td><td>{mins:g}</td></tr>")
        elif k == "boss":
            det = " · ".join(f"{b['id'].split('-')[-1]}{'⭐' if b['b'].get('must') else ''}{'❤' if b['hp'] else '+'}" for b in bk["items"])
            rows.append(f"<tr><td>{name}</td><td>{esc(det)}</td><td>5</td></tr>")
        elif name and k != "head":
            rows.append(f"<tr><td>{name}</td><td></td><td></td></tr>")
    traps = []
    seen = set()
    for rid in pack["rooms"]:
        pass
    for t in pack.get("traps", []):
        if t["id"] not in seen:
            seen.add(t["id"])
            traps.append(f"<tr><td>{esc(t['id'].split('-')[-1])}</td><td>{esc(t.get('mis', ''))}</td><td>{esc(t.get('where', ''))}</td></tr>")
    nb = sum(1 for f in findings if f["level"] == "⛔")
    nw = sum(1 for f in findings if f["level"] == "⚠")
    ni = sum(1 for f in findings if f["level"] == "ℹ")
    fl = "".join(f"<tr><td>{f['level']} {esc(f['code'])}</td><td>{esc(f.get('where', ''))}</td><td>{esc(f['msg'])}</td></tr>"
                 for f in findings if f["level"] != "ℹ")
    src = "".join(f"<tr><td>{esc(k)}</td><td>{esc(v['folder'])} / {esc(v['file'])}</td><td style='font-size:7pt'>{esc(v['sha256'][:16])}</td></tr>"
                  for k, v in record["sources"].items())
    body = f"""
<h2 class="ab">교사용 한 장 — {esc(' · '.join(pack['rooms']))} {esc(pack['title'])}</h2>
<div class="meta">⏱ 예상 {pack['est']:g}분 (권장 {pack['target']} · 수업 {pack['minutes']}분) = {esc(pack['formula'])}</div>
<div class="meta">던전 {esc(pack['dungeon']['name'])} ({esc(pack['dungeon']['id'])}) · {esc(pack['dungeon']['how'])} · 보스 {esc(pack['dungeon']['boss_name'])}</div>
<div style="margin:1.5mm 0 1mm;font-size:9pt">{'<br>'.join(esc(s) for s in pack['std'])}</div>
<table class="tt"><tr><th>순서</th><th>문항(수준 · id)</th><th>분</th></tr>{''.join(rows)}</table>
<table class="tt"><tr><th>오개념</th><th>틀린 생각</th><th>나오는 곳</th></tr>{''.join(traps)}</table>
<div style="break-before:page"></div>
<h2 class="ab">만든 기록</h2>
<table class="tt"><tr><td>명령</td><td>{esc(record['command'])}</td></tr>
<tr><td>고른 것</td><td>{esc(record['picked'])}</td></tr>
<tr><td>만든 때</td><td>{esc(record['made_at'])} · 조립기 {esc(record['tool'])}</td></tr>
<tr><td>검사</td><td>⛔ {nb} · ⚠ {nw} · ℹ {ni}{' · 선생님 「계속」' if record.get('go_on') else ''}</td></tr></table>
<table class="tt"><tr><th>원본 층</th><th>판 폴더 / 파일</th><th>sha256</th></tr>{src}</table>
<table class="tt"><tr><th>검사</th><th>곳</th><th>내용</th></tr>{fl or '<tr><td colspan=3>⛔ · ⚠ 없음</td></tr>'}</table>
"""
    return _page(f"{pack['id']} 교사용", body, font_dir)


def _warns_html(ws, seen=None):
    """오개념 꼬리표 한 줄(⚠ 이런 실수 조심). 문제 바로 밑에 붙인다. 한 장에서 같은 말은 한 번만."""
    seen = _WARN_SEEN if seen is None else seen
    out = []
    for w in ws or []:
        if w in seen:
            continue
        seen.add(w)
        out.append(f'<div class="tw">⚠ 이런 실수 조심: {fmt(w)}</div>')
    return "".join(out)


_WARN_SEEN: set = set()
_FIT = [0]   # 지금 찍는 학습지의 2쪽 맞추기 단계 (STEP 규칙 줄 수를 줄임)


def _share_fig(rows: list) -> str:
    """같은 그림이 두 칸 이상에 되풀이되면 묶음 위에 한 번만 그림(칸의 fig 는 지움). 그림 HTML 을 돌려줌."""
    shared = ""
    figs = [json.dumps(r["fig"], sort_keys=True, ensure_ascii=False) for r in rows if r.get("fig")]
    if len(figs) >= 2:
        top = max(set(figs), key=figs.count)
        if figs.count(top) >= 2:
            nums = []
            for r in rows:
                if r.get("fig") and json.dumps(r["fig"], sort_keys=True, ensure_ascii=False) == top:
                    shared = shared or figsvg.render(r["fig"])
                    r["fig"] = None
                    nums.append(str(r.get("num") or "").strip())
    return shared
