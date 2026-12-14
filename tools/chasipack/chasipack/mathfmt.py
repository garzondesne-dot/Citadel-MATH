r"""수식 조판: 원고의 「a/b」 · 「½」 를 교과서처럼 위아래로 쌓은 분수로.

하나의 읽기(parse)에서 두 꼴을 냄:
- html(t): 학습지 · 미리보기 · PDF 용 <span class="fr"><span class="nu">a</span><span class="de">b</span></span>
- tex(t):  앱 팩 용 $\frac{a}{b}$ (앱은 KaTeX 로 그림). 순환소수 점(U+0307)은 $\dot{3}$.
규칙
- 「/」 양옆에 빈칸이 있으면 분수가 아님(「 / 」 = 나눔 표시 글).
- 분자 = 「/」 바로 왼쪽의 괄호 묶음 (…)·{…} (바깥 괄호는 지움) 또는 수 · 문자 · √ 가 이어진 덩어리(6x, 2√3, 9π, x²).
- 분모 = 오른쪽의 괄호 묶음 또는 √? + 수 하나 또는 문자 덩어리 (「1/2x」 = ½x, 「1/5√10」 = ⅕√10).
- km/h 같은 단위는 그대로.
- ÷ 는 손대지 않음(나눗셈 기호 그대로).
"""
import re

UNITS_L = {"km", "m", "cm", "mm", "kg", "g", "L", "mL", "원"}
UNITS_R = {"h", "s", "초", "분", "시간", "L", "kg", "g", "m", "cm", "개", "명", "min"}
VULGAR = {"½": ("1", "2"), "⅓": ("1", "3"), "⅔": ("2", "3"), "¼": ("1", "4"), "¾": ("3", "4"),
          "⅕": ("1", "5"), "⅖": ("2", "5"), "⅗": ("3", "5"), "⅘": ("4", "5"), "⅙": ("1", "6"), "⅛": ("1", "8")}
SUP = "²³⁴⁵⁶⁷⁸⁹⁰¹ⁿ"
DOT = "\u0307"
OPEN, CLOSE = {"(": ")", "{": "}"}, {")": "(", "}": "{"}


def _is_num(c):
    return c.isdigit() or c == "." or c == DOT


def _is_let(c):
    return ("a" <= c <= "z") or ("A" <= c <= "Z") or c in "πθα"


def _left(t, i):
    """t[i] == '/' → (시작, 분자 글, 괄호였나) 또는 None"""
    j = i - 1
    if j < 0:
        return None
    if t[j] == "!" and j > 0 and t[j - 1] in CLOSE:   # (n − r)! 은 괄호째
        depth, k = 0, j - 1
        while k >= 0:
            if t[k] in CLOSE: depth += 1
            elif t[k] in OPEN: depth -= 1
            if depth == 0: break
            k -= 1
        if k < 0:
            return None
        return k, t[k:j + 1], True
    if t[j] in CLOSE:
        depth, k = 0, j
        while k >= 0:
            if t[k] in CLOSE: depth += 1
            elif t[k] in OPEN: depth -= 1
            if depth == 0: break
            k -= 1
        if k < 0:
            return None
        return k, t[k + 1:j], True
    k = j
    while k >= 0 and (_is_num(t[k]) or _is_let(t[k]) or t[k] == "√" or t[k] in SUP or t[k] == "!" or t[k] in "ₙᵣ"):
        k -= 1
    s = t[k + 1:i]
    if not s or not any(ch.isdigit() or _is_let(ch) for ch in s):
        return None
    return k + 1, s, False


def _right(t, i):
    """(끝 다음 자리, 분모 글, 괄호였나) 또는 None"""
    j = i + 1
    if j >= len(t):
        return None
    if t[j] in OPEN:
        depth, k = 0, j
        while k < len(t):
            if t[k] in OPEN: depth += 1
            elif t[k] in CLOSE: depth -= 1
            if depth == 0: break
            k += 1
        if k >= len(t):
            return None
        if k + 1 < len(t) and t[k + 1] == "!":      # (n − r)! 은 괄호째
            return k + 2, t[j:k + 2], True
        return k + 1, t[j + 1:k], True
    k = j
    if t[k] == "√":
        k += 1
    if k < len(t) and t[k] == "ₙ":
        k += 1
    if k < len(t) and _is_num(t[k]):
        while k < len(t) and _is_num(t[k]): k += 1
        while k > j + 1 and t[k - 1] in (".", DOT) and not (k < len(t) and t[k].isdigit()): k -= 1   # 「1/5.」 문장 끝 마침표는 분모 아님
    elif k < len(t) and _is_let(t[k]):
        while k < len(t) and (_is_let(t[k]) or _is_num(t[k])): k += 1
    else:
        return None
    while k < len(t) and (t[k] in SUP or t[k] == "!"): k += 1
    s = t[j:k]
    return k, s, False


def parse(t: str):
    """글 → 조각 목록: str 또는 ('frac', 분자 조각들, 분모 조각들)"""
    out, buf, i = [], [], 0
    while i < len(t):
        c = t[i]
        if c in VULGAR:
            if buf: out.append("".join(buf)); buf = []
            a, b = VULGAR[c]
            out.append(("frac", [a], [b])); i += 1; continue
        if c == "/" and i > 0 and i + 1 < len(t) and not t[i - 1].isspace() and not t[i + 1].isspace():
            cur = "".join(buf)
            L = _left(cur + t[i:], len(cur))
            R = _right(t, i)
            if L and R:
                ls, ltxt, _ = L
                re_, rtxt, _ = R
                bare = lambda s: re.fullmatch(r"[A-Za-z가-힣]+", s or "")
                unit = ltxt in UNITS_L and rtxt in UNITS_R
                path = bool(re.search(r"[A-Za-z_]\.|\.[A-Za-z_]", ltxt + " " + rtxt)) or (t[re_:re_ + 1] != "" and t[re_:re_ + 1] in "/_")
                if not unit and not path and not (bare(ltxt) and len(ltxt) > 3):
                    # 단항식 나눗셈 6x²y/2x: 분자에 문자가 있고 분모가 수로 끝나면 뒤 문자까지 분모(12-13 M2 학생 검증)
                    if re.search(r"[A-Za-z]", ltxt) and re.fullmatch(r"\d+", rtxt or "") and re_ < len(t) and _is_let(t[re_]):
                        while re_ < len(t) and (_is_let(t[re_]) or _is_num(t[re_]) or t[re_] in SUP): re_ += 1
                        rtxt = t[i + 1:re_]
                    pre = cur[:ls]
                    fr = ("frac", parse(ltxt), parse(rtxt))
                    if pre.endswith("(") and t[re_:re_ + 1] == ")" and not pre[:-1].rstrip().endswith(("÷", "×", "·")) \
                            and not re.search(r"[A-Za-z가-힣]$", pre[:-1]) and (t[re_ + 1:re_ + 2] not in SUP or not t[re_ + 1:re_ + 2]) \
                            and t[re_ + 1:re_ + 2] != "^":
                        pre = pre[:-1]; re_ += 1            # (½)x → ½x : 교과서처럼 괄호 없이
                    elif re.search(r"\([−-]$", pre) and t[re_:re_ + 1] == ")" and re.match(r"[A-Za-z√(]", t[re_ + 1:re_ + 2] or "") \
                            and not pre[:-2].rstrip().endswith(("÷", "×", "·")):
                        pre = pre[:-2] + pre[-1]; re_ += 1  # (−½)x → −½x
                    if pre: out.append(pre)
                    buf = []
                    out.append(fr)
                    i = re_; continue
        buf.append(c); i += 1
    if buf: out.append("".join(buf))
    return out


def html(t: str) -> str:
    """이미 esc 된 HTML 글에 씀(태그 밖 글만 바꿈)."""
    parts = re.split(r"(<[^>]+>)", t)
    return "".join(p if p.startswith("<") else _h(parse(p)) for p in parts)


def _h(nodes):
    o = []
    for n in nodes:
        if isinstance(n, str):
            # √9 · √0.04 · √x 도 지붕을 씌워 근호 모양을 한 문제 안에서 같게
            # √(x − 2) · √(−3): 괄호 대신 지붕이 안을 덮게 (괄호 안에 괄호가 없을 때만, 12-13 C1 학생 검증)
            n = re.sub(r"√\(([^()]+)\)(?![²³⁴ⁿ^])", r'<span class="sq">√<span class="sqb">\1</span></span>', n)
            o.append(re.sub(r"√(−?\d+(?:\.\d+)?|[a-zA-Z])", r'<span class="sq">√<span class="sqb">\1</span></span>', n)); continue
        f = f'<span class="fr"><span class="nu">{_h(n[1])}</span><span class="sl">/</span><span class="de">{_h(n[2])}</span></span>'
        if o and o[-1].endswith("√"):   # √(1/4): 근호 지붕이 분수 전체를 덮게 (교과서처럼)
            o[-1] = o[-1][:-1]; f = f'<span class="sq">√<span class="sqb">{f}</span></span>'
        o.append(f)
    return "".join(o)


def _texesc(s):
    s = re.sub(r"(\d)" + DOT, r"\\dot{\1}", s)
    s = s.replace("√", r"\sqrt{}").replace("−", "-").replace("π", r"\pi ").replace("·", r"\cdot ")
    s = re.sub(r"\\sqrt\{\}(\d+|[a-zA-Z])", r"\\sqrt{\1}", s)
    for k, v in {"²": "^2", "³": "^3", "⁴": "^4", "ⁿ": "^n"}.items(): s = s.replace(k, v)
    s = re.sub(r"([가-힣][가-힣 ]*)", r"\\text{\1}", s)
    return s


def _t(nodes):
    o = []
    for n in nodes:
        if isinstance(n, str): o.append(_texesc(n))
        else: o.append(r"\frac{" + _t(n[1]) + "}{" + _t(n[2]) + "}")
    return "".join(o)


def tex(t: str) -> str:
    """앱 팩 글: 분수 · 순환소수가 든 덩어리만 $…$ 로 감싸고 나머지 글은 그대로."""
    if not t:
        return t
    nodes = parse(t)
    o = []
    for n in nodes:
        if isinstance(n, str):
            n = re.sub(r"(\d+(?:\.\d*)?(?:\d" + DOT + r")+\d*)", lambda m: "$" + _texesc(m.group(1)) + "$", n)
            n = "".join(x if x.startswith("$") else re.sub(r"√(−?\d+(?:\.\d+)?|[a-zA-Z])", r"$\\sqrt{\1}$", x) for x in re.split(r"(\$[^$]*\$)", n))
            o.append(n)
        elif o and o[-1].endswith("√"):
            o[-1] = o[-1][:-1]; o.append("$\\sqrt{" + _t([n]) + "}$")
        else:
            o.append("$" + _t([n]) + "$")
    return "".join(o)


def has_math(t: str) -> bool:
    return any(not isinstance(n, str) for n in parse(t or "")) or DOT in (t or "") or "√" in (t or "")


def plain(t: str) -> str:
    """PDF 글 비교(W2)용: 쌓은 분수를 찍힌 순서대로 「분자/분모」 로 (괄호 없이)."""
    def p(nodes):
        return "".join(n if isinstance(n, str) else p(n[1]) + "/" + p(n[2]) for n in nodes)
    return p(parse(t or ""))
