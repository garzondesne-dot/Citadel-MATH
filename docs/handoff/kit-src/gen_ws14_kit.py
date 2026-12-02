# 📦 꾸러미 예시 학습지 = 14차시 레이드용 v2 그대로 · 🔑 입장 열쇠 상자만 뺌 (2026-12-02 · 📚 차시팩 #1 · DECISIONS 4572 「차시 만들기 리뉴얼」)
#   까닭: 열쇠(keys)는 우리 앱 전용 덧칸이라 다른 학교 팩 도우미가 따라 하지 않게 · 나머지 글 · 숫자 · 칸은 수업에 쓴 v2 와 한 글자도 같음(판 0 = 예시 팩)
#   쓰는 법: PLAYWRIGHT_BROWSERS_PATH=/opt/pw-browsers python3 gen_ws14_kit.py <출력.pdf>   (같은 이름 .html 도 나옴)
import os, sys
WS = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', 'tools', 'worksheet')
src = open(os.path.join(WS, 'gen_ws14v2.py'), encoding='utf8').read()
for a, b in [("pg(goal + review, keybox + p1_left, p1_right, 1)", "pg(goal + review, p1_left, p1_right, 1)"),
             ("(14차시) · 레이드용 v2'", "(14차시) · 레이드용 예시'"),
             ("<title>학습과정 14차시 레이드용 v2 (함수) v2</title>", "<title>예시 학습지 14차시 함수 (모두의 던전 꾸러미)</title>")]:
    assert src.count(a) == 1, a
    src = src.replace(a, b)
sys.path.insert(0, os.path.abspath(WS))
import wslib  # 블라인드(미래교육상 12/11 · DECISIONS 34860c6): 머리말 학교 이름 → ○○고등학교
_h = wslib.header
wslib.header = lambda lesson, rng: _h(lesson, rng).replace('한국항만물류고등학교', '○○고등학교')
exec(compile(src, 'gen_ws14_kit', 'exec'), {'__name__': '__main__', '__file__': os.path.join(WS, 'gen_ws14v2.py')})
