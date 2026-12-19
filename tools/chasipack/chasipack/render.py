"""③ 찍어 내기 — 학습지 · 정답 별책 · 교사용 한 장 HTML (00-3 판형 R1~R7 · B1~B8).

판단은 꼬리표가 한다(그때그때 정하지 않음):
  R4 개념 = 2단 · R5 블록 안 문항이 모두 답만 쓰는 꼬리표 → 2단, 하나라도 [계산][서술] → 1단 + 계산 1개당 22mm
  R6 몬스터 무리(옛 소레이드) = 1단 표(졸개 · 대장 문장, 질문 40% · 나의 풀이 60%) + ✍ 서술 연습 칸 · R7 메모 = 남은 공간 점선 하나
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
from .checks import ANSWER_ONLY, choices_text, needs_choices, print_text

HERE = os.path.dirname(__file__)
REPO = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
BLANK_RE = re.compile(r"\(\s*[　 ]+\s*\)|□|_{3,}|=\s*$|\(\s*\)")
LVNAME = {"🌱": "기초", "⚔": "표준", "🔥": "도전"}


def esc(s) -> str:
    return html.escape(str(s if s is not None else ""))


SR_BL = re.compile(r"⟪(.*?)⟫")


def sr_blank(t: str, show: bool = False) -> str:
    """소레이드 꼴 줄: ⟪답⟫ = 빈칸(답 길이만큼). show=True 면 답을 굵게(정답 별책)."""
    out, last = [], 0
    for m in SR_BL.finditer(t):
        out.append(fmt(t[last:m.start()]))
        a = m.group(1)
        out.append(f'<b class="bla">{fmt(a)}</b>' if show else f'<span class="bl" style="min-width:{max(2.4, len(a) * 0.75 + 1.2):.1f}em"></span>')
        last = m.end()
    out.append(fmt(t[last:]))
    return "".join(out)


def fmt(s: str) -> str:
    """원본 글 → HTML: **굵게** · 순환소수 점(U+0307) · 행렬 [[a, b; c, d]]."""
    t = esc(s)
    mats = []
    t = re.sub(r"\[\[([^\[\]]+)\]\]", lambda m: (mats.append(m.group(1)), f"\x00{len(mats) - 1}\x00")[1], t)
    t = texfmt.html(t)      # 12-13 교과서식 수식(선생님 확인): 분수 쌓기 · 근호 · 소문자 변수 기울임 · 위 첨자 · 연산 양옆 한 칸
    t = re.sub(r"\x00(\d+)\x00", lambda m: f"[[{mats[int(m.group(1))]}]]", t)
    t = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", t)
    t = re.sub(r"(\d)̇", r'<span class="rd">\1</span>', t)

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
.it .fl{display:block;margin:1mm 0 0 4mm;white-space:nowrap}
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
table.sr td.q b.mob{white-space:nowrap}table.sr tr.cap td{border-width:2px;background:#fbf6ea}table.sr tr.cap td.q b.mob{color:#8a3a12}
.srw{border:1px solid #555;border-radius:2mm;padding:1.2mm 2mm 0;margin:-1.6mm 0 3.2mm;break-inside:avoid;page-break-inside:avoid}.srw .srh{font-size:9pt;font-weight:700}.srw .srh span{font-weight:400;color:#555}
.srw .ln i{display:block;height:7.5mm;border-bottom:1px solid #aaa}.srw .ln i:last-child{border-bottom:0}
.sr2{border:1.3px solid #6a7fa8;border-radius:2mm;padding:1.6mm 2.2mm;font-size:9.8pt;break-inside:avoid;margin-bottom:2mm}
.sr2 .srq{margin-bottom:1.4mm}.sr2 .ph{display:inline-block;border:1px solid #b5832a;color:#8a5a10;border-radius:3mm;padding:0 1.6mm;font-size:8.6pt;font-weight:700;background:#fff7e6}
.sr2 .srls{border:1px solid #9aa8c8;border-radius:1.6mm;padding:1mm 2mm}.sr2 .srl{line-height:2.05}.sr2 .srl b.mob{white-space:nowrap;color:#4a3a8a}.sr2 .srl.cap b.mob{color:#8a3a12}
.sr2 .bl{display:inline-block;border-bottom:1px solid #222;height:1.1em;vertical-align:-.15em;margin:0 .2em}
.srw.dare{border:1.3px dashed #8a3a12;background:#fffaf5}.srw.dare .srh{color:#8a3a12}.srw.dare .dq{font-size:9.8pt;margin:.8mm 0}.srw.dare .ph{display:inline-block;border:1px solid #b5832a;color:#8a5a10;border-radius:3mm;padding:0 1.6mm;font-size:8.6pt;font-weight:700;background:#fff7e6}
.srw.dare .da{font-size:9.6pt;font-weight:700;padding:1mm 0 1.6mm}.srw.dare .bl{display:inline-block;border-bottom:1px solid #222;height:1.1em;vertical-align:-.15em}
.sr2 .srb{margin-top:1.4mm;background:#fff6dc;border-radius:1.4mm;padding:1mm 2mm;color:#6a4a00}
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
.party{border:1.3px dashed #b8962f;background:#fbf6ea;border-radius:2mm;padding:1.6mm 2.4mm;margin:0 0 2.4mm;font-size:9.6pt;break-inside:avoid}.party span{display:block;color:#555;font-size:8.6pt}
.lockb .mbox{border-style:dashed;border-color:#c9b37a;background:#fffbf1}.lk{font-weight:400;font-size:8.4pt;color:#8a6d1f;margin-left:1.5mm}
.cboss{border:1.6px solid #b8862b;background:#fdf6e6;border-radius:2mm;padding:1.6mm 2.4mm;break-inside:avoid}.cboss .ln{height:8mm;border-bottom:1px solid #aaa}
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
.cols .space{height:15mm}
.pill{display:block;background:#24466b;color:#fff;border-radius:3mm;padding:.8mm 3mm;font-weight:800;font-size:10pt;margin:0 0 1.2mm}
.pill small{font-weight:400;opacity:.85;font-size:8pt;margin-left:1.5mm}
.cbox{border:1.3px solid #333;border-radius:1.6mm;padding:1.6mm 2.4mm;margin-bottom:1.2mm}
.cbox .df{font-size:9.4pt;margin-bottom:.8mm}.cbox .e{font-size:8.8pt;color:#444}.cbox .hint{color:#999;font-size:8.4pt;display:block;min-height:9mm}
.ckr{border:1px dashed #9a9a9a;border-radius:1.6mm;padding:1mm 2mm;font-size:8.8pt;margin-bottom:2.4mm}
.mbox{border:1.2px solid #6b84a3;border-radius:2mm;padding:1.4mm 2.2mm}
table.sr{font-size:9pt}table.sr td.q{width:56%}table.sr td.a{width:44%;height:11mm}.srw .ln i{height:7mm}
.cols .memo{min-height:24mm}
.cols .fig svg,.cols .two .fig svg{max-width:44mm;max-height:34mm}
.cols .fig{margin:.4mm 1.5mm .4mm 0}
.cols .bh{color:#3d2470}
.cols .mbox .it{margin:0 0 1.2mm}
.oxl .it{margin:0 0 1mm}
.ckr .ckh{font-weight:700;color:#1f6b3a;font-size:8.8pt}.ckr .it{margin:.3mm 0}
.zone{border:1.6px dashed #8a6d1f;border-radius:2mm;padding:1mm 2.4mm;margin:1mm 0 2mm;font-size:9pt;background:#fbf6e6}
.zone b{color:#7a5a00}
.gate{border:1.6px solid #1f6b3a;border-radius:2mm;padding:1.4mm 2.2mm}
.demo{border:1.3px solid #b8862b;background:#fdf8ec;border-radius:2mm;padding:1mm 2.2mm;font-size:9pt}.demo .dh{color:#7a5a00;margin-right:1mm}.demo .dsub{display:block;font-size:7.6pt;color:#8a7a55}.demo .dl i{display:block;height:5.5mm;border-bottom:1px dotted #aaa}
.sheet{break-before:page;page-break-before:always}
.words{display:inline-block;font-size:8.4pt;color:#333;border:1px solid #b9c0cc;padding:.2mm 2.4mm;margin:0 0 1mm}
.cbox .df{font-size:9.4pt;margin-bottom:1mm}.cbox .df u.fa{text-decoration:underline;text-underline-offset:2px;font-weight:600}.cbox .ex{font-size:8.7pt;color:#333;margin-top:.6mm}.cbox .warn{font-size:8.4pt;color:#8a2f2f;margin-top:.6mm}
.pill.sum{background:#3d6b4f}.sumb div{font-size:9pt;margin:.4mm 0}
"""


# 교과서 디자인판과 같은 색 띠(12-14 사용자 확정 「우리만의 특징」): CHASIPACK_BAND=1 이면 켬
BAND_CSS = """
.cols .blk{position:relative;padding-left:3.2mm!important;border-left:1.6mm solid var(--band,#bbb);border-radius:1mm}
.blk[data-k=concept]{--band:#1d5fc4}.blk[data-k=concept] .pill{background:#1d5fc4}
.blk[data-k^=monster],.blk[data-k^=extra],.blk[data-k^=soraid]{--band:#e06a12}.blk[data-k^=monster] .bh,.blk[data-k^=extra] .bh,.blk[data-k^=soraid] .bh{color:#b4500a}
.blk[data-k^=boss]{--band:#c62f3f}.blk[data-k^=boss] .bh{color:#c62f3f}
.blk[data-k=key],.blk[data-k=recall],.blk[data-k=ox_past],.blk[data-k=shelter]{--band:#4b3aa8}
.blk[data-k=summary]{--band:#1d5fc4}.blk[data-k=summary] .pill.sum{background:#1d5fc4}
.blk[data-k=demo]{--band:#178a52}.demo{border-color:#178a52;background:#eef8f1}.demo .dh{color:#11683d}
.blk[data-k^=boss_more]{--band:#c62f3f}.blk[data-k=gate]{--band:#c62f3f}
.blk[data-k=memo]{--band:#9aa0ad}
.rh .sb{background:#4b3aa8}.pill{background:#1d5fc4}.goalr b{color:#1d5fc4}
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


FILL_RE = re.compile(r"^(?:(.*?(?:시오|하여라)\.)\s+)?(\S.*?)[ 　]*　{2,}[ 　]*(→?)\s*$")


LABEL_RE = re.compile(r"^(.*?(?:시오|하여라)\.)\s+(\S[^.?]*?:\s*\(\s*[　 ]+\s*\).*)$")


def _fill_tail(t: str) -> tuple[str, str]:
    """「…쓰시오. 23 　약수: 　　　　 →」 꼴: 물음 뒤 채울 줄을 다음 줄로, 빈칸 · 화살표 뒤를 ( ) 칸으로."""
    m = FILL_RE.match(t or "")
    if not m:
        m2 = LABEL_RE.match(t or "")   # 「…쓰시오. 49의 약수: ( ) → 소수 / 합성수: ( )」 → 채울 줄은 다음 줄로
        return (m2.group(1), m2.group(2)) if m2 else (t, "")
    tail = re.sub(r"[ 　]+", " ", m.group(2)).strip() + " (　　　　　)" + (" → (　　　　)" if m.group(3) else "")
    return m.group(1) or "", tail


STEM_RE = re.compile(r"^(.{2,40}?)\s*답하시오\.\s+(\S.+)$")


def _drop_stem(t: str, has_fig: bool) -> str:
    """묶음에서 떼어 낸 문항 앞의 「그림에서 l ∥ m 일 때 답하시오.」: 뒤 글이 같은 조건을 다시 말하거나,
    그림 없이 「그림을 보고」만 남으면 앞머리를 뺌(원고 묶음 머리글이 그대로 붙은 꼴)."""
    m = STEM_RE.match(t or "")
    if not m:
        return t
    stem, rest = m.groups()
    core = re.sub(r"^(그림을 보고|그림에서|다음 그림에서|다음을 보고)\s*", "", stem).strip()
    core = re.sub(r"\s*(일 때|에 대하여|에서)$", "", core).strip()
    if not core:
        return t if has_fig else rest
    return rest if core.replace(" ", "") in rest.replace(" ", "") else t


# 원고 서식이 학습지 칸에 그대로 붙은 꼴 (checks V24 가 씀 · 12-16 선생님 「전체 조사해서 다시 안 생기게」)
RAW_PATS = {
    "화살표 뒤 빈칸 없음": r"→\s*$",
    "라벨 뒤 빈칸 없음": r"[가-힣A-Za-z0-9]\s*:\s*(?:→|$)",
    "괄호 밖 맨 빈칸": r"(?<![\(（])[ ]?　{2,}(?![　 ]*[\)）])",
    "마크다운 찌꺼기": r"`|^#{1,6}\s|~~|\[\s*\]|\]\(",
    "원고 메타 표시": r"\bP\d\d\s*·|형평\s*:|\bK\d\s*·|\[(계산|단답|서술)\]",
    "게임 칸 표시 ★": r"★(?!필수)|게임 칸",
    "빈 괄호 ()": r"\(\)",
    "한 글자 줄임 답 「x」": r"「(?!이」)[가-힣]」",
    "빈 따옴표 「 」": r"「\s*」",
}


def print_issues(text: str, has_fig: bool = False) -> list[str]:
    """학습지에 실제로 찍힐 꼴(다듬기 뒤)에 남은 원고 서식."""
    t, tail = _fill_tail(_drop_stem(text, has_fig))
    t = (t + " " + tail).strip() if tail else t
    return [k for k, pt in RAW_PATS.items() if re.search(pt, t, re.M)]


def _items_html(rows: list[dict], two: bool) -> str:
    """rows: {num, lv, text, fig, tag, extra}"""
    out = []
    for r in rows:
        r = {**r, "text": _drop_stem(r["text"], bool(r.get("fig")))}
        t, tail = _fill_tail(r["text"])
        if tail and not t:          # 묶음 물음이 위에 따로 있으면 채울 줄만 → 한 줄 그대로
            r, tail = {**r, "text": tail}, ""
            t = r["text"]
        elif tail:
            r = {**r, "text": t + " " + tail}
            t = r["text"]
        ans = "" if (_has_blank(t) or r["tag"] in ("OX",) and "(" in t) else ' <span class="ans">→ (　　　　　)</span>'
        if r["tag"] == "OX" and not _has_blank(t):
            ans = ' <span class="ans">( ○ / ✕ )</span>'
        lv = f'<span class="lv">{r["lv"]}</span>' if r.get("lv") else ""
        pre = r.get("pre", "")
        post = r.get("post", "")
        fig = figsvg.render(r.get("fig"))
        space = ""
        if not two and r["tag"] in ("계산", "서술"):
            space = '<div class="space"></div>'
        did = f' data-id="{esc(r["id"])}"' if r.get("id") else ""
        out.append(f'<div class="it"{did}>{pre}<span class="n">{esc(r["num"])}</span>{lv}{(fmt(t[:-len(tail)].rstrip()) + '<span class="fl">' + fmt(tail) + '</span>') if tail else fmt(t)}{ans if two or r["tag"] not in ("계산", "서술") else ""}{post}{fig}{space}</div>')
    return f'<div class="{"two" if two else "one"}">' + "".join(out) + "</div>"


def use_def(c: dict) -> bool:
    """개념 빈칸 글(def): 빈칸 답이 숫자 하나뿐인 것(예 계산이 빈칸이 된 것)은 쓰지 않음."""
    d, a = c.get("def"), c.get("def_ans") or []
    if not d or not a or d.count("(") < len(a):
        return False
    return not all(re.fullmatch(r"[−\-]?[\d.,/ ]+", str(x).strip()) for x in a)


def _def_html(c: dict, printed: list, bno: int) -> str:
    if not use_def(c):
        return ""
    printed.append({"id": c["id"], "text": c["def"], "block": bno})
    return f'<div class="df">{fmt(c["def"])}</div>'


BLANK_RE = re.compile(r"\(\s*[　 ]*\s*\)")


def blank_ok(a) -> bool:
    """M-04 규칙 (c) 12-19: 빈칸은 낱말 · 식 하나만. 한글이 든 답은 12자 이하 · 3어절 이하일 때만 빈칸,
    한글 없는 식은 24자 이하일 때만. 넘으면 빈칸을 만들지 않고 답을 밑줄로 그대로 찍는다."""
    a = str(a).strip()
    if not re.search(r"[가-힣]", a):
        return len(a) <= 24
    return len(a) <= 12 and len(a.split()) <= 3


def _shape(t: str, ans: list) -> dict:
    """빈칸 글 t 의 긴 답은 채워 넣음. 돌려줌: t(남은 빈칸만 ( )) · ans(남은 빈칸 답) · full(채운 답, 순서대로) ·
    plain(채운 글 = 찍힌 글 비교용)."""
    it = iter(ans)
    keep, full = [], []

    def sub(m):
        a = next(it, None)
        if a is None:
            return m.group(0)
        if blank_ok(a):
            keep.append(a)
            return m.group(0)
        full.append(str(a))
        return f"\ue000{len(full) - 1}\ue001"
    t2 = BLANK_RE.sub(sub, t)
    plain_t = re.sub("\ue000(\\d+)\ue001", lambda m: full[int(m.group(1))], t2)
    return {"t": t2, "ans": keep, "full": full, "plain": plain_t}


def _defs(c: dict) -> list[dict]:
    """STEP 칸 정의 글: defs(원고 굵은 낱말 정의 문장 여럿) → 없으면 def(한 문장) → 없으면 [].
    12-19 M-04: 긴 답 빈칸은 채워서(밑줄) 돌려줌 → 문장 전체가 빈칸이 되는 일 없음."""
    ds = [d for d in (c.get("defs") or []) if d.get("t") and d.get("ans")]
    if not ds and use_def(c):
        ds = [{"t": c["def"], "ans": c["def_ans"]}]
    return [{**_shape(d["t"], list(d["ans"])), "src": d} for d in ds]


def _def_body(d: dict) -> str:
    """정의 한 줄 HTML: 남은 빈칸은 ( ), 채운 긴 답은 밑줄."""
    h = fmt(d["t"])
    return re.sub("\ue000(\\d+)\ue001", lambda m: f'<u class="fa">{fmt(d["full"][int(m.group(1))])}</u>', h)


def _fill(t: str, ans: list) -> str:
    it = iter(ans)
    return re.sub(r"\(\s*[　 ]*\s*\)", lambda m: str(next(it, "( )")), t)


def _step_html(c: dict, printed: list, bno: int) -> str:
    """레이드 학습지 v2 STEP 칸(12-13 선생님 확인): 낱말 상자 → 교과서식 정의 빈칸 → 예 → 함정. 「쉽게 말하면」 구어체는 쓰지 않음."""
    ds = _defs(c)
    out = []
    if ds:
        words = []
        for d in ds:
            for a in d["ans"]:
                if a not in words:
                    words.append(a)
        if any(re.search(r"[가-힣]", w) for w in words):
            out.append(f'<div class="words">낱말 상자 [ {" · ".join(fmt(w) for w in words)} ]</div>')
        body = "".join(f'<div class="df">{_def_body(d)}</div>' for d in ds)
        for d in ds:
            printed.append({"id": c["id"], "text": d["plain"], "block": bno})
    elif c.get("lead"):
        body = f'<div class="df">{fmt(c["lead"])}</div>'
        printed.append({"id": c["id"], "text": c["lead"], "block": bno})
    else:
        body = '<div class="hint">✏ 설명을 듣고 정의를 한 줄로 정리해요</div>'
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
        ds = _defs(c)
        line = _fill(ds[0]["plain"], ds[0]["ans"]) if ds else (c.get("lead") or "")
        if line:
            rows.append(f'<div><b>{fmt(t0)}</b> : {fmt(line)}</div>')
    if not rows:
        return ""
    return '<div class="blk" data-k="summary"><div class="pill sum">📝 오늘 정리</div><div class="cbox sumb">' + "".join(rows) + "</div></div>"


LAYOUT = os.environ.get("CHASIPACK_LAYOUT", "raid")
BAND = os.environ.get("CHASIPACK_BAND", "1") != "0"   # 12-14 사용자 확정: 교과서 디자인판과 같은 색 띠(기본 켬, 0 이면 끔)   # raid = 2쪽 좌우 2분할(12-13 선생님 채택) · classic = 예전 판형


def worksheet(pack: dict, font_dir=None, layout: str | None = None) -> tuple[str, list[dict]]:
    """학습지 HTML 과 W 검사에 쓸 '찍은 글' 목록."""
    raid = (layout or LAYOUT) == "raid"
    parts: dict[str, list] = {"top": [], "left": [], "right": [], "end": [], "sheet": []}
    printed = []        # {"id", "text", "block", "label"}
    blocks_html = []
    bno = 0
    for bk in pack["blocks"]:
        bno += 1
        k = bk["kind"]
        h = ""
        if k == "head":
            goal = "".join(f"<div>{('①②③④⑤⑥⑦⑧⑨⑩'[i] if i < 10 else f'{i + 1}.')} {fmt(g)}</div>" for i, g in enumerate(pack["goal"])) if pack["goal"] else ""
            std = " · ".join(re.sub(r"\]\s.*", "]", s) for s in pack["std"] if s)
            cs = pack.get("castle")
            if raid and cs:   # 🏰 성채: 방식에 맞는 이름(원정 기록지 · 의뢰서 · 자유 도전 안내지)
                due = f" · 마감 {esc(cs['due'])}" if cs["mode"] == "quest" and cs.get("due") else (" · 마감 ______" if cs["mode"] == "quest" else "")
                parts["top"].append(
                    f'{mk(bno)}<div class="rh"><div class="sb">{esc(pack["book"].split(" ")[0])}<small>{esc(pack["floor"])}</small></div>'
                    f'<div class="tt"><h1>{cs["icon"]} {esc(cs["sheet"])}</h1><div class="meta">{esc(pack["title"])} · {esc(cs["name"])}({esc(cs["use"])}){due} · {esc(cs["scope"])} 성채 · {esc(cs["span"])} 마무리 · ⏱ 약 {pack["est"]:g}분</div></div>'
                    f'<div class="nm"><div>학년 &nbsp; 반 &nbsp; 번</div><div>이름</div></div></div>{mk(bno, True)}')
                continue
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
        elif k == "concept":
            cs = []
            for c in bk["concepts"]:
                ck = ""
                cks = c.get("checks") or ([c["check"]] if c.get("check") else [])
                if bk.get("show_check") and cks:
                    ck = ('<div class="ck"><div class="ckh">✅ 개념 OX 점검 <span class="sub">설명 뒤 함께 풀기 · 맞으면 ○, 틀리면 ✕</span></div>'
                          + "".join(f'<div class="it">{i}. {fmt(o["t"])} <span class="ans">( ○ / ✕ )</span></div>' for i, o in enumerate(cks, 1)) + '</div>')
                    for o in cks:
                        printed.append({"id": o["id"], "text": o["t"], "block": bno})
                if raid:
                    n = bk.get("step", 1) + len(cs)
                    t0, _, t1 = str(c["title"]).partition(" — ")
                    cs.append(f'<div class="cc"><div class="pill">STEP {n} {fmt(t0)}{f"<small>{fmt(t1)}</small>" if t1 else ""}</div>'
                              f'{_step_html(c, printed, bno)}'
                              + (f'<div class="ckr">{ck[len("<div class=\"ck\">"):-len("</div>")]}</div>' if ck else "") + '</div>')
                    continue
                cs.append(f'<div class="cc"><div class="t">📘 {fmt(c["title"])}</div>'
                          f'<div class="e">💬 {fmt(c.get("easy", ""))}</div>{ck}</div>')
            h = ('<div class="bh">📘 오늘의 개념</div><div class="two">' + "".join(cs) + "</div>") if not raid else "".join(cs)
        elif k == "demo":   # 👩‍🏫 교사 예제(12-17): 선생님이 먼저 풀어 보이는 문제 · 학생은 따라 적음
            d = bk["d"]
            printed.append({"id": f'{bk["g"]["room"]}-demo{d.get("mon")}', "text": d.get("q", ""), "block": bno})
            h = (f'<div class="demo"><b class="dh">👩‍🏫 예제</b> {fmt(d.get("q", ""))}'
                 f'<span class="dsub">선생님 풀이를 보고 따라 적어요</span><div class="dl"><i></i></div></div>')
        elif k in ("monster", "extra"):
            g = bk["g"]
            rows = []
            for s in g["subs"]:
                t = _sub_text(g, s)
                rows.append({"id": s["p"]["id"], "num": s["label"] or "", "text": t, "tag": s["p"].get("tag"),
                             "fig": s["p"]["vers"][0].get("fig")})
                printed.append({"id": s["p"]["id"], "text": _drop_stem(t, bool(s["p"]["vers"][0].get("fig"))), "block": bno, "label": g["label"],
                                "ch": needs_choices((g.get("instr") or "") + " " + t, s["p"]["vers"][0].get("ch"))})
            two = all(r["tag"] in ANSWER_ONLY for r in rows)
            # 같은 그림이 여러 칸에 되풀이되면 묶음 위에 한 번만 그림(쪽 넘김 방지)
            shared = ""
            figs = [json.dumps(r["fig"], sort_keys=True, ensure_ascii=False) for r in rows if r.get("fig")]
            if len(figs) >= 2:
                top = max(set(figs), key=figs.count)
                if figs.count(top) >= 2:
                    for r in rows:
                        if r.get("fig") and json.dumps(r["fig"], sort_keys=True, ensure_ascii=False) == top:
                            shared = shared or figsvg.render(r["fig"])
                            r["fig"] = None
            instr = f'<div class="instr">{fmt(g["instr"])}</div>' if g.get("instr") else ""
            instr += shared
            kn = f' <span class="sub">{fmt(g["kind_name"])}</span>' if g.get("kind_name") else ""
            body = instr + _items_html(rows, two)
            lk = f'<span class="lk">🔒 {g["open_no"]}방 배운 뒤 · 지금은 표시만</span>' if g.get("locked") else ""
            h = f'<div class="bh">{sprite(g.get("print"))}{fmt(g["title"])}{kn}{lk}</div>' + (f'<div class="mbox">{body}</div>' if raid else body)
            if g.get("locked"):
                h = f'<div class="lockb">{h}</div>'
        elif k == "soraid" and bk["g"]["subs"][0]["p"]["vers"][0].get("sr"):
            g = bk["g"]
            p = g["subs"][0]["p"]
            v0 = p["vers"][0]
            if v0.get("sr"):
                # 12-19 선생님 소레이드 꼴: 시험 서술형 한 문제 → 한 풀이의 다음 줄을 짧은 빈칸으로(①②③ 졸개 · 👹 대장) → 💡 근거 → ✍ 서술형 답(흐름 힌트)
                sr = v0["sr"]
                printed.append({"id": p["id"], "text": sr["q"], "block": bno, "label": g["label"]})
                ls = sr["lines"]
                rows_h = []
                for si, ln in enumerate(ls):
                    cap = si == len(ls) - 1
                    mob = '<b class="mob cap">👹 대장</b>' if cap else f'<b class="mob">👾 {"①②③④⑤⑥"[si]}</b>'
                    rows_h.append(f'<div class="srl{" cap" if cap else ""}">{mob} {sr_blank(ln)}</div>')
                    printed.append({"id": p["id"], "text": max((x.strip() for x in SR_BL.split(ln)[::2]), key=len), "block": bno})
                bas = f'<div class="srb">💡 근거 : {sr_blank(sr["basis"])}</div>' if sr.get("basis") else ""
                fig = figsvg.render(v0.get("fig"))
                fl = f' <span>({fmt(sr["flow"])})</span>' if sr.get("flow") else ""
                if sr.get("dare"):
                    # 12-19 선생님: 첫 문항은 예제처럼 선생님과 함께(빈칸 · 근거), 바로 아래 숫자 바꾼 판을 도움 없이 = 도전할 학생만
                    dq = sr["dare"]["q"]
                    printed.append({"id": p["id"], "text": dq, "block": bno, "label": g["label"]})
                    srw_html = (f'<div class="srw dare" data-k="srw"><div class="srh">⚔ 도전 · 숫자 바꾼 문제 <span>도전할 사람만 · 도움 없이 혼자</span></div>'
                                f'<div class="dq"><span class="ph">📷 서술형</span> {fmt(dq)}</div>'
                                '<div class="ln">' + '<i></i>' * 5 + '</div><div class="da">답 : <span class="bl" style="min-width:12em"></span></div></div>')
                else:
                    srw_html = (f'<div class="srw" data-k="srw"><div class="srh">✍ 서술형 답{fl}</div>'
                                '<div class="ln">' + '<i></i>' * 4 + '</div></div>')
                h = (f'<div class="bh">{sprite(g.get("print"))}{fmt(g["title"])} <span class="sub">{"👩‍🏫 선생님과 함께" if sr.get("dare") else "👾 졸개 → 👹 대장"}</span></div>'
                     f'<div class="sr2"><div class="srq"><span class="ph">📷 서술형</span> {fmt(sr["q"])}</div>{fig}'
                     f'<div class="srls">{"".join(rows_h)}</div>{bas}</div>')
        elif k == "soraid":
            g = bk["g"]
            p = g["subs"][0]["p"]
            v0 = p["vers"][0]
            trs = [f'<tr><td class="ctx" colspan="2">{fmt(v0.get("ctx", ""))}</td></tr>'] if v0.get("ctx") else []
            printed.append({"id": p["id"], "text": v0.get("ctx", ""), "block": bno, "label": g["label"]})
            steps = v0.get("steps", [])
            for si, st in enumerate(steps):
                t = st.get("ws") or st.get("q", "")   # 고르기 단계: q 는 보기 뺀 글(앱), ws 는 보기까지 든 인쇄 글
                cap = si == len(steps) - 1          # 몬스터 무리(12-15): 풀이 한 문장 = 졸개, 마지막 결론 = 대장
                lab = st.get("label", "") or ("대장" if cap else f"졸개 {si + 1}")
                trs.append(f'<tr{" class=\"cap\"" if cap else ""}><td class="q"><b class="mob">{"👹" if cap else "👾"} {esc(lab)}</b> {fmt(t)}</td><td class="a"></td></tr>')
                printed.append({"id": p["id"], "text": t, "block": bno})
            fig = figsvg.render(v0.get("fig"))
            # 무리를 다 잡은 뒤 = 졸개부터 대장까지 풀이 전체를 서술형으로 이어 쓰는 빈 연습 칸(늘 붙음, 블록과 한 덩어리)
            # 규칙표(12-15): 연습 칸은 표 바로 뒤 「따로 한 덩어리」 → 큰 무리 표가 단(칸)을 다 채우면 연습 칸만 다음 자리로 넘어감(빈 쪽 · 블록 잘림 없음)
            srw_html = ('<div class="srw" data-k="srw"><div class="srh">✍ 서술 연습 <span>졸개 1 부터 대장까지, 풀이를 처음부터 끝까지 문장으로 이어 써 보세요.</span></div>'
                   '<div class="ln">' + '<i></i>' * 4 + '</div></div>')
            h = (f'<div class="bh">{sprite(g.get("print"))}{fmt(g["title"])} <span class="sub">👾 졸개 → 👹 대장</span>'
                 f'</div>{fig}<table class="sr">' + "".join(trs) + "</table>")
        elif k == "gate":
            rows = []
            for i, it in enumerate(bk["items"], 1):
                t = it["v"].get("q", "")
                if needs_choices(t, it["v"].get("ch")):   # M-06 12-19: 새 판 q 에는 보기가 없음(ch 에 따로) → 보기형이면 붙임
                    t = t.rstrip() + " " + choices_text(it["v"]["ch"])
                rows.append({"num": f"{i}.", "text": t, "tag": it["p"].get("tag"), "fig": it["v"].get("fig"),
                             "post": f' <span class="link">↩ {esc(re.sub(r"몬스터 (\d+)", r"\1번 몬스터 ", it["from"]).strip())} 새 숫자</span>'})
                printed.append({"id": it["p"]["id"], "text": t, "block": bno, "ch": needs_choices(it["v"].get("q", ""), it["v"].get("ch"))})
            two = all(r["tag"] in ANSWER_ONLY for r in rows)
            h = ('<div class="bh">🚪 확인의 문 <span class="sub">이 시간 마무리 · 숫자만 바뀐 문제</span></div>'
                 f'<div class="gate">{_items_html(rows, two)}</div>')
        elif k in ("boss", "boss_more"):
            dn = pack["dungeon"]
            rows = []
            for i, b in ((b["no"], b) for b in bk["items"]):
                bb = b["b"]
                t = print_text(bb)
                star = '<span class="star">⭐필수</span>' if bb.get("must") else ("" if b["hp"] else '<span class="bonus">⭐보너스</span>')
                link = ""
                if b["link_txt"]:   # 「몬스터 n」 글자는 칸 자르기용이라 여기서는 「n번 몬스터」로 씀(W3)
                    lk = re.sub(r"몬스터 (\d+)((?:\(\d+\))*)", lambda m: f"{m.group(1)}번 몬스터 {m.group(2)}".strip(), b["link_txt"])
                    link = f' <span class="link">↩ {esc(lk)}</span>'

                rows.append({"num": f"{i}.", "text": t, "tag": bb.get("tag"), "pre": star, "post": link,
                             "fig": bb["vers"][0].get("fig")})
                printed.append({"id": b["id"], "text": t, "block": bno, "label": "형성평가" if k == "boss" else "",
                                "ch": needs_choices(t, bb["vers"][0].get("ch"))})
            two = all(r["tag"] in ANSWER_ONLY for r in rows)
            hp = sum(1 for b in bk["items"] if b["hp"])
            sub = " · ".join(pack["rooms"]) if len(pack["rooms"]) > 1 else ""
            if k == "boss_more":
                h = f'<div class="bh">👑 보스 후보 더 풀기 <span class="sub">⭐보너스</span></div>' + _items_html(rows, two)
            else:
                h = (f'<div class="bh">{sprite(dn.get("boss_print"), 18)}👑 형성평가 · {esc(dn["boss_name"])} '
                 f'<span class="sub">{esc(sub)}</span><span class="hp">체력 {"❤" * hp} {hp}칸</span></div>'
                 + _items_html(rows, two))
        elif k == "memo":
            h = '<div class="memo">✏ 풀이 · 메모</div>'
        elif k == "castle_party":   # 🏰 누가 가는가: 원정 = 반 전체 · 의뢰 = 혼자 또는 3~4명 파티 · 자유 = 가고 싶은 용사
            cs = pack["castle"]
            line = {"expedition": ("원정대", "우리 반 전체 · 내 이름 ____________", "문제마다 먼저 혼자 → 짝과 맞춰 보기 → 다 같이."),
                    "quest": ("파티", "① ________ ② ________ ③ ________ ④ ________", "혼자 받아도 되고, 3~4명이 함께 받아도 돼요."),
                    "free": ("도전자", "____________", "가고 싶은 방만 골라 가요. 푼 방에 ✔ · 다 못 풀어도 괜찮아요.")}[cs["mode"]]
            h = (f'<div class="party"><b>{line[0]}</b> {line[1]}<span>{line[2]} 💎 보상은 처음 깰 때만 · 다시 만난 문제는 숫자가 바뀌어 나와요'
                 + (" · 🔒 방은 그 차시를 배운 뒤에 열려요" if cs["locked"] else "") + '</span></div>')
            if raid:
                parts["top"].append(f'<div data-k="party">{mk(bno)}{h}{mk(bno, True)}</div>')
                continue
        elif k == "castle_boss":   # 👑 성채 보스 = 되돌아보기(문항 아님 · 형성평가 글자 안 씀)
            h = ('<div class="cboss"><div class="bh">👑 성채 보스 · 되돌아보기</div>'
                 '<div style="font-size:9pt">틀렸거나 헷갈린 생각 하나를 골라, 왜 틀렸는지 한 문장으로.</div>'
                 '<div class="ln"></div></div>')
        if bk.get("zone") == "hidden":
            h = ('<div class="zone"><b>⚔ 도전 구역 · 별지(선택)</b> 선생님이 고를 때만 나눠 줘요. 오늘 학습지와 형성평가를 끝낸 뒤 더 풀어요.</div>') + h
        elif bk.get("zone") == "deep":
            h = ('<div class="zone"><b>🔥 심층부 · 별지(선택)</b> 도전 구역까지 끝내고 더 깊이 가고 싶은 사람만 풀어요.</div>') + h
        dk = k + ("-wave" if isinstance(bk.get("g"), dict) and bk["g"].get("wave") else "")
        deep = (isinstance(bk.get("g"), dict) and bk["g"].get("layer") in ("hidden", "deep")) or k == "boss_more"
        one = f'<div class="blk" data-k="{dk}">{mk(bno)}{h}{mk(bno, True)}</div>'
        if k == "soraid":
            one += srw_html
        if deep and bk.get("zone") and not raid and not any("sheet" in x for x in blocks_html):
            one = '<div class="sheet"></div>' + one
        blocks_html.append(one)
        if raid:   # 왼쪽 = 열쇠 · 개념 · OX / 오른쪽 = 🌱 본문 몬스터 · 보스 · 🚪 / 끝 = 메모 / 별지(선택) = ⚔ 도전 구역 · 🔥 심층부
            if pack.get("castle"):   # 🏰 성채: 방을 앞 절반 왼쪽 · 뒤 절반 오른쪽, 보스는 오른쪽 끝
                ng = len(pack["groups"])
                gi = next((i for i, g in enumerate(pack["groups"]) if bk.get("g") is g), ng)
                parts["left" if gi < (ng + 1) // 2 else "right"].append(one)
                continue
            if k == "boss" and not any('data-k="summary"' in x for x in parts["right"]):
                sm = _summary_html(pack)   # 📝 오늘 정리(공식 정의 한 줄씩) → 그다음 형성평가가 맨 끝
                if sm:
                    parts["right"].append(sm)
            parts["end" if k == "memo" else "right"].append(one)   # 12-17: 교과서 순서 그대로 한 흐름(좌우 칸은 위에서 아래로 이어 흐름)
    if raid:
        right = parts["right"]
        sheet = parts["sheet"]
        body = "".join(parts["top"]) + '<div class="cols">' + "".join(parts["left"] + right + parts["end"]) + "</div>"
        if sheet:   # 별지(선택): 새 쪽에서 좌우 2단
            body += f'<div class="sheet"><div class="rh"><div class="sb">{esc(pack["book"].split(" ")[0])}<small>{esc(pack["floor"])}</small></div><div class="tt"><h1>별 지 · {esc(" · ".join(r.split("-")[-1] for r in pack["rooms"]))}방</h1><div class="meta">선택 · ⚔ 도전 구역 · 🔥 심층부 · {esc(pack["title"])}</div></div><div class="nm"><div>학년 &nbsp; 반 &nbsp; 번</div><div>이름</div></div></div><div class="cols">' + "".join(sheet) + "</div></div>"
        return _page(f"{pack['id']} 학습지", body, font_dir, RAID_CSS + (BAND_CSS if BAND else "")), printed
    return _page(f"{pack['id']} 학습지", "".join(blocks_html), font_dir), printed


def answers(pack: dict, font_dir=None) -> str:
    out = [f'<h2 class="ab">정답 · 해설 별책 — {esc(" · ".join(pack["rooms"]))} {esc(pack["title"])}</h2>']
    def row(k, a, sol, extra=""):
        return f'<div class="ak"><span class="k">{k}</span> {fmt(a)} {extra}<div class="sol">{fmt(sol)}</div></div>'
    for bk in pack["blocks"]:
        k = bk["kind"]
        if k == "key":
            for i, kk in enumerate(bk["items"], 1):
                v = kk["p"]["vers"][0]
                out.append(row(f"🔑{i}", _show_a(kk["p"], v), v.get("sol", ""), f"<span class='sub'>({kk['id']})</span>"))
        elif k == "recall":
            for l in bk["lines"]:
                out.append(row("🔁", "원고 참고", l["q"], f"<span class='sub'>({esc(l['tag'])})</span>"))
        elif k in ("ox_past", "shelter"):
            nm = "⭕ 지난" if k == "ox_past" else "⭕ 쉼터"
            for i, o in enumerate(bk["items"], 1):
                out.append(row(f"{nm} {i}.", "○" if o["a"] else "✕", o.get("why", "")))
        elif k == "gate":
            for i, it in enumerate(bk["items"], 1):
                out.append(row(f"🚪 확인 {i}.", _show_a(it["p"], it["v"]), it["v"].get("sol", ""), f"<span class='sub'>({esc(it['from'])} 새 숫자)</span>"))
        elif k == "concept" and LAYOUT == "raid" and any(d["ans"] for c in bk["concepts"] for d in _defs(c)):
            for i, c in enumerate(bk["concepts"], bk.get("step", 1)):
                for d in _defs(c):
                    if d["ans"]:
                        out.append(row(f"📘 STEP {i} 빈칸", " · ".join(str(x) for x in d["ans"]), d["plain"]))
            if bk.get("show_check"):
                out += _ck_rows(bk, row)
        elif k == "concept" and bk.get("show_check"):
            out += _ck_rows(bk, row)
        elif k == "demo":
            d = bk["d"]
            out.append(row(f"👩‍🏫 예제 ({bk['g']['label']} 앞)", " ".join(str(x) for x in (d.get("a") or [])), d.get("q", "")))
        elif k in ("monster", "extra"):
            g = bk["g"]
            for s in g["subs"]:
                v = s["p"]["vers"][0]
                out.append(row(f"{g['label']} {s['label']}", _show_a(s["p"], v), v.get("sol", "")))
        elif k == "soraid" and bk["g"]["subs"][0]["p"]["vers"][0].get("sr"):
            g = bk["g"]
            sr = g["subs"][0]["p"]["vers"][0]["sr"]
            for si, ln in enumerate(sr["lines"]):
                lab = "대장" if si == len(sr["lines"]) - 1 else f"졸개 {'①②③④⑤⑥'[si]}"
                out.append(row(f"{g['label']} {lab}", " · ".join(SR_BL.findall(ln)), "", f"<div class='sol'>{sr_blank(ln, True)}</div>"))
            if sr.get("basis"):
                out.append(row(f"{g['label']} 💡 근거", " · ".join(SR_BL.findall(sr["basis"])), "", f"<div class='sol'>{sr_blank(sr['basis'], True)}</div>"))
            if sr.get("dare"):
                dl = sr["dare"].get("lines", [])
                out.append(row(f"{g['label']} ⚔ 도전(숫자 바꾼 문제)", " · ".join(SR_BL.findall(dl[-1])) if dl else "원고 참고", "",
                               "<div class='sol'>" + "<br>".join(sr_blank(x, True) for x in dl) + f"<br>채점: 흐름({sr.get('flow', '')})이 이어지고 결론까지 썼는지 본다.</div>"))
            else:
                out.append(row(f"{g['label']} ✍ 서술형 답", "풀이 흐름 채점", f"흐름: {sr.get('flow', '')} · 근거를 쓰고 결론(대장)까지 썼는지 본다."))
        elif k == "soraid":
            g = bk["g"]
            v = g["subs"][0]["p"]["vers"][0]
            for st in v.get("steps", []):
                a = st.get("a", "")
                if st.get("mode") == "choice" and str(a).isdigit() and st.get("ch") and int(a) < len(st["ch"]):
                    a = "①②③④⑤⑥"[int(a)] + " " + st["ch"][int(a)]
                out.append(row(f"{g['label']} {st.get('label', '')}", str(a), ("💡 " + st["why"]) if st.get("why") else ""))
            flow = " → ".join(f"{st.get('label', '')}: {st.get('a', '')}" for st in v.get("steps", []) if st.get("mode") != "choice")
            out.append(row(f"{g['label']} ✍ 서술 연습", "풀이 흐름 채점", f"졸개 순서대로 이어졌는지 · 결론(대장)까지 썼는지 본다. 흐름: {flow}"))
        elif k in ("boss", "boss_more"):
            for i, b in ((b["no"], b) for b in bk["items"]):
                v = b["b"]["vers"][0]
                lk = f"<span class='link'>← {esc(b['link_txt'])}</span>" if b["link_txt"] else "<span class='link'>개념 확인</span>"
                star = "⭐필수 " if b["b"].get("must") else ("" if b["hp"] else "⭐보너스 ")
                out.append(row(f"형성평가 {i}. [{b['id'].split('-')[-1]}]", _show_a(b["b"], v), v.get("sol", ""), f"{star}{lk}"))
    return _page(f"{pack['id']} 정답", "".join(out), font_dir)


def _ck_rows(bk, row):
    out = []
    for n, c in enumerate(bk["concepts"], bk.get("step", 1)):
        for i, o in enumerate(c.get("checks") or ([c["check"]] if c.get("check") else []), 1):
            out.append(row(f"✅ STEP {n} 점검 {i}.", "○" if o["a"] else "✕", o.get("why", "")))
    return out


def _show_a(p: dict, v: dict) -> str:
    a = str(v.get("a", ""))
    if p.get("type") == "choice" and a.isdigit() and v.get("ch"):
        return f"{'①②③④⑤⑥⑦⑧'[int(a)]} {v['ch'][int(a)]}"
    if p.get("type") == "ox":
        return "○" if a.upper() in ("O", "TRUE") else "✕"
    return a


def teacher(pack: dict, findings: list[dict], record: dict, font_dir=None) -> str:
    """교사용 한 장: 앞면 = 수업 흐름 · ⏱ · 오개념 / 뒷면 = 만든 기록 · 검사 결과(원칙 6)."""
    rows = []
    for bk in pack["blocks"]:
        k = bk["kind"]
        name = {"head": "머리", "key": "🔑 입장 열쇠", "recall": "🔁 지난 방 확인", "ox_past": "⭕ 지난 방 OX",
                "concept": "📘 개념 + ✅ OX 점검", "demo": "👩‍🏫 교사 예제", "shelter": "⭕ 쉼터 OX", "boss": "👑 보스", "gate": "🚪 확인의 문(새 숫자 2)",
                "boss_more": "👑 보스 후보 더(⭐보너스)", "memo": "✏ 메모"}.get(k)
        if k in ("monster", "extra", "soraid"):
            g = bk["g"]
            name = g["title"]
            det = " · ".join(f"{s['label']}{s['p']['id'].split('-')[-1]}" for s in g["subs"])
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
