r"""교과서식 수식 표기 (교과서 원고 PDF · 레이드 학습지 공용)

HTML 의 태그 밖 글에만 손댐. <code> · <pre> · <script> · <style> 안은 그대로.
규칙 (표기만 바꿈 · 글자 내용은 그대로)
 1. 분수 a/b · (−1/2) · ½ → 위아래로 쌓은 분수 (chasipack mathfmt 과 같은 읽기)
 2. √9 · √x · √(1/4) → 지붕 있는 근호
 3. 소문자 변수(a, b, x, y, n …) → 기울인 세리프 (교과서처럼). 단위(cm, km, kg …) · sin · cos · 낱말은 그대로
 4. 지수 ²³ · ᵃᵇ → 위 첨자(<sup>), 문자 지수는 기울임
 5. 이항 연산 × ÷ = + − < > ≤ ≥ 양옆에 얇은 빈칸 (부호 +3 · −2 는 붙임)
"""
import re, os
from . import mathfmt

HERE = os.path.dirname(os.path.abspath(__file__))
UNITS = {"cm", "mm", "km", "m", "kg", "g", "mg", "L", "mL", "dL", "h", "s", "min", "t", "ha", "a",
         "sin", "cos", "tan", "log", "max", "min", "mod", "lim", "cm²", "cm³", "m²", "m³"}
UNIT_WORDS = {"cm", "mm", "km", "kg", "mg", "mL", "dL", "min", "sin", "cos", "tan", "log", "max", "mod", "lim", "ha"}
SUPMAP = {"²": "2", "³": "3", "⁴": "4", "⁵": "5", "⁶": "6", "⁷": "7", "⁸": "8", "⁹": "9", "⁰": "0", "¹": "1",
          "ⁿ": "n", "ᵃ": "a", "ᵇ": "b", "ᶜ": "C", "ˣ": "x", "ʸ": "y", "ᵐ": "m", "ᵏ": "k", "⁻": "−", "⁺": "+"}
SUPCH = "".join(SUPMAP)
TS = " "   # 연산 기호 양옆 한 칸 (교과서처럼 고르게)
OPS = "×÷=<>≤≥≠"
OPERAND_L = r"[0-9A-Za-z)\]}²³⁴⁵⁶⁷⁸⁹⁰¹ⁿᵃᵇᶜˣʸᵐᵏπ°%√̇]"
OPERAND_R = r"[0-9A-Za-z(\[{√π−+\-]"

CSS = """
@font-face{font-family:"BMVar";font-style:italic;src:url("%s")}
.v{font-family:"BMVar","Times New Roman",serif;font-style:italic;font-size:1.08em;letter-spacing:.01em;padding-right:.04em}
sup.e{font-size:.68em;vertical-align:.52em;line-height:0;margin-left:.02em}
sup.e .v{font-size:1.05em}
.fr{display:inline-flex;flex-direction:column;vertical-align:middle;text-align:center;line-height:1.12;margin:0 .12em;font-size:.94em;position:relative}
.fr>.nu{border-bottom:.07em solid currentColor;padding:0 .2em .05em}
.fr>.de{padding:.05em .2em 0}
.fr>.sl{position:absolute;left:0;top:50%%;width:1px;height:1px;overflow:hidden;color:transparent;font-size:1px}
.fr .fr{font-size:.86em}
table.ladder{width:auto!important;border-collapse:collapse;margin:4px 0 6px 18px;font-size:1.05em}
table.ladder td{border:0!important;padding:1px 8px;text-align:center}
table.ladder td.ld{border-right:1.4px solid #222!important;text-align:right}
table.ladder tr.u td.ln{border-bottom:1.4px solid #222!important}
.sq{white-space:nowrap}.sq>.sqb{display:inline-block;border-top:.07em solid currentColor;padding:.02em .06em 0;margin-left:-.04em;line-height:1.1}
"""


def font_url():
    for p in [os.path.join(HERE, "fonts", "LiberationSerif-Italic.ttf"),
              os.path.join(HERE, "..", "fonts", "LiberationSerif-Italic.ttf"),
              "/usr/share/fonts/truetype/liberation/LiberationSerif-Italic.ttf"]:
        if os.path.exists(p):
            return "file:///" + p.replace(os.sep, "/").lstrip("/")
    return ""


def css():
    return CSS % font_url()


def _vars(s):
    """글 조각(태그 없음) 안의 소문자 변수 → <span class=v>"""
    def rep(m):
        w = m.group(0)
        if w in UNIT_WORDS or len(w) > 3:
            return w
        pre, post = s[max(0, m.start() - 1):m.start()], s[m.end():m.end() + 1]
        # 단위: 숫자 바로 뒤 m · g · L · h · s · t 는 단위로 봄 (예: 5 m, 3kg)
        if w in UNITS and re.match(r"[0-9 ]", pre or "x") and not re.match(r"[²³A-Za-z(]", post or " ") and w not in "abcnxyz":
            return w
        return "".join(f'<span class="v">{c}</span>' for c in w)
    # 영문 낱말(4글자 이상, 대문자 섞인 꼬리표 P03 · K1 등)은 건드리지 않음
    return re.sub(r"(?<![A-Za-z_])[a-z]{1,3}(?![A-Za-z_])", rep, s)


def _sups(s):
    def rep(m):
        inner = "".join(SUPMAP[c] for c in m.group(0))
        return f'<sup class="e">{inner}</sup>'
    return re.sub(f"[{SUPCH}]+", rep, s)


def _ops(s):
    s = re.sub(rf"(?<={OPERAND_L})\s*([{OPS}])\s*(?={OPERAND_R})", lambda m: TS + m.group(1) + TS, s)
    # 이항 + − : 왼쪽이 피연산자(수 · 문자 · 닫는 괄호)일 때만
    s = re.sub(rf"(?<={OPERAND_L})\s*([+−])\s*(?=[0-9A-Za-z(√π])", lambda m: TS + m.group(1) + TS, s)
    return s


FACT = re.compile(r"((?:[0-9a-zₙᵣPC]+!?|\([^()가-힣]*\)!?)) / ((?:[0-9a-zₙᵣPC]+!?|\([^()가-힣]*\)!?))")


def _fact(t):
    """n! / (n − r)! 처럼 계승이 든 나눗셈은 띄어 써도 분수로 쌓음"""
    return FACT.sub(lambda m: m.group(1) + "/" + m.group(2) if "!" in m.group(0) else m.group(0), t)


def _text(t):
    t = _fact(t)
    # 1 · 2 분수 · 근호 (mathfmt 가 태그를 만듦 → 그 뒤 태그 밖 글만 다시 처리)
    t = mathfmt.html(t)
    parts = re.split(r"(<[^>]+>|&[#a-zA-Z0-9]+;)", t)
    out = []
    for p in parts:
        if p.startswith("<") or p.startswith("&"):
            out.append(p); continue
        p = _ops(p)
        p = _sups(p)            # <sup> 태그가 생김 → 아래 _vars 는 태그 밖만
        q = re.split(r"(<[^>]+>|&[#a-zA-Z0-9]+;)", p)
        out.append("".join(x if x.startswith("<") else _vars(x) for x in q))
    return "".join(out)


SKIP = re.compile(r"(<(code|pre|script|style|svg)\b.*?</\2>)", re.S | re.I)


LADDER = re.compile(r"<pre><code>((?:\s*\d+ \) [\d ]+\n)+\s*[\d ]+\n?)</code></pre>")


def _ladder(m):
    rows = [l.strip() for l in m.group(1).strip("\n").split("\n") if l.strip()]
    tr = []
    for l in rows:
        if ")" in l:
            d, n = [x.strip() for x in l.split(")", 1)]
            cells = "".join(f'<td class="ln">{x}</td>' for x in n.split())
            tr.append(f'<tr class="u"><td class="ld">{d}</td>{cells}</tr>')
        else:
            cells = "".join(f"<td>{x}</td>" for x in l.split())
            tr.append(f"<tr><td></td>{cells}</tr>")
    return '<table class="ladder">' + "".join(tr) + "</table>"


def html(body: str) -> str:
    body = LADDER.sub(_ladder, body)
    chunks = SKIP.split(body)
    res, i = [], 0
    while i < len(chunks):
        c = chunks[i]
        if i % 3 == 1:
            res.append(c); i += 2; continue
        parts = re.split(r"(<[^>]+>)", c)
        res.append("".join(p if p.startswith("<") else _text(p) for p in parts))
        i += 1
    return "".join(res)
