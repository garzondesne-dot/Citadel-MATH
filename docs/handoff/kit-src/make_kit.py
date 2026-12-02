# 📦 「모두의던전_차시팩_만들기_꾸러미.zip」 만들기 (2026-12-02 · 📚 차시팩 #1 · DECISIONS 「🛠️ 차시 만들기 리뉴얼」)
#   ① 00_먼저_읽어요.pdf · 02_설치_안내.pdf (각 A4 1쪽 · 글 = 이 파일 안) ② kit-v2 폴더 검사(파일 목록 · 예시 팩 검사) ③ zip
#   쓰는 법: PLAYWRIGHT_BROWSERS_PATH=/opt/pw-browsers python3 make_kit.py <kit-v2 폴더> <출력 zip>
import os, sys, zipfile, subprocess
from playwright.sync_api import sync_playwright
from pypdf import PdfReader
KIT, OUT = sys.argv[1:3]
HERE = os.path.dirname(os.path.abspath(__file__))
DATE = '2026-12-02'
FILES = ['00_먼저_읽어요.pdf', '01_학습지도우미_지침_v2.txt', '02_설치_안내.pdf', '03_차시팩도우미_지침_v3.txt', '04_레이드용_학습지_틀.docx',
         '05_예시_학습지_14차시.html', '05_예시_학습지_14차시.pdf', '06_예시_차시팩_14차시.json', '07_도감_ID_목록.txt']

CSS = '''@page{size:A4;margin:0}*{box-sizing:border-box}
body{margin:0;font-family:"Noto Sans CJK KR",sans-serif;color:#1d1d1f;font-size:9.6pt;line-height:1.5}
.page{width:210mm;height:297mm;padding:11mm 13mm 10mm;position:relative;overflow:hidden}
h1{font-size:16pt;margin:0 0 1mm}.sub{color:#555;font-size:9pt;margin-bottom:3mm}
h2{font-size:11pt;margin:3.2mm 0 1.4mm;color:#1b3d6b;border-bottom:1.5px solid #2a4a8a;padding-bottom:.6mm}
.st{display:flex;gap:2.4mm;margin:1.3mm 0;align-items:flex-start}.st .n{flex:0 0 7mm;height:7mm;border-radius:50%;background:#2a4a8a;color:#fff;font-weight:800;text-align:center;line-height:7mm;font-size:10pt}
.st b{font-size:10pt}.st .d{color:#333;font-size:9pt}
ul{margin:.6mm 0 .6mm 5mm;padding:0}li{margin:.5mm 0}
table{border-collapse:collapse;width:100%;font-size:8.8pt;margin:1mm 0}td,th{border:1px solid #9aa;padding:.9mm 1.6mm;vertical-align:top}th{background:#eef2f8}
.lic{border:1.5px solid #2a4a8a;border-radius:2mm;padding:2mm 3mm;margin-top:3mm;font-size:9pt;background:#f6f8fc}
.note{font-size:8.6pt;color:#555}.k{font-family:"DejaVu Sans Mono",monospace;font-size:8.6pt;background:#f1f1f1;padding:0 1mm;border-radius:1mm}
.ft{position:absolute;bottom:8mm;left:13mm;right:13mm;font-size:8pt;color:#777;border-top:1px solid #ccc;padding-top:1mm}
'''
FT = f'<div class="ft">모두의 던전 · 김찬우 · CC BY-NC 4.0 · {DATE} 판</div>'

STEPS = [
    ('자료 한 번에 받기', '이 꾸러미 (지금 끝!)'),
    ('📝 우리 양식 학습지 만들기', '🤖 AI 로: 「02_설치_안내」대로 「학습지 도우미」를 만들고 교과서 쪽 · 차시를 주면 학습지가 나와요 → 브라우저로 열어 인쇄 → PDF 저장<br>✍️ 직접: 「04_레이드용_학습지_틀.docx」를 한글 · 워드 · 구글 문서로 열어 채우고 PDF 저장 (「05_예시_학습지_14차시」를 옆에 띄워 보며)'),
    ('학습지 PDF 로 팩 받기', '「차시 팩 도우미」에 학습지 PDF 를 올리고 「차시 팩 만들어 줘」 → 팩 JSON + 검산 표 · 정답 확인은 선생님 몫'),
    ('zip 만들기', '팩 JSON 1개 + 학습지 PDF 1개 (+ 영상) · zip 안 파일 이름은 영어 · 숫자만 (예: <span class="k">ex09.json</span> · <span class="k">ex09-worksheet.pdf</span>)'),
    ('📦 올리기', '앱 「📦 차시 팩 → 올리기」 · 「고칠 칸」이 나오면 「📋 AI 에 붙일 문구 복사」 → 같은 AI 대화에 붙여 넣기 → 고친 팩으로 다시 올리기'),
    ('🧪 테스트로 처음부터 끝까지', '앱 「⚔️ 수업 → 🧪 테스트」로 한 판 해 보기 · 이상하면 손으로 고치지 말고 팩을 고쳐 다시 올리기'),
]
first = f'''<div class="page"><h1>📦 「모두의 던전」 차시 팩 만들기 꾸러미</h1>
<div class="sub">선생님 수업 학습지를 「모두의 던전」 레이드 수업(차시 팩)으로 만드는 자료 묶음이에요. 과목은 무엇이든 됩니다. 앱 「📦 차시 팩 → 🛠️ 차시 만들기」 6단계와 같은 순서예요.</div>
<h2>6단계 지도</h2>
{''.join(f'<div class="st"><div class="n">{i + 1}</div><div><b>{t}</b><div class="d">{d}</div></div></div>' for i, (t, d) in enumerate(STEPS))}
<div class="note" style="margin-top:1.5mm">💡 먼저 해 보기: 「06_예시_차시팩_14차시.json」 + 「05_예시_학습지_14차시.pdf」를 zip 하나로 묶어 5 · 6단계를 해 보면 흐름이 한눈에 보여요(예시 id = <span class="k">sample-14</span> · 선생님 차시를 덮지 않음 · 다 보면 🗑️ 지우기).</div>
<h2>우리 양식에서 꼭 지킬 것 (AI · 직접 같음)</h2>
<ul><li>칸 제목 글자 그대로: <b>🔁 전시 확인 · 생각 열기 · STEP n · 👾 몬스터 n · 문제 n) ★ · 📝 오늘 정리 · 👑 보스 · n차시 형성평가</b> — 앱이 이 글자로 칸 그림을 잘라요.</li>
<li>한 차시 = ★ 몬스터 문제 3개(어려운 「산」 1개) + 형성평가 3 ~ 4문항 · 수업 45분 이하 · 남는 문제는 「더 해 보기」(수업 밖 도전).</li>
<li>문제마다 학생이 직접 쓰는 빈칸 · 풀이 칸은 넉넉히 · 형성평가 문항마다 확인하는 몬스터 하나.</li>
<li>문제는 그 문제 글만 보고 풀리게(앱에서는 문항이 한 화면에 하나씩 떠요) · 학생 이름 · 사진 · 실제 시험 문항은 넣지 않기.</li></ul>
<h2>파일</h2>
<table><tr><th style="width:44%">파일</th><th>쓰는 곳</th></tr>
<tr><td>00_먼저_읽어요.pdf</td><td>이 글</td></tr>
<tr><td>01_학습지도우미_지침_v2.txt</td><td>2단계 · AI 「학습지 도우미」 고정 지침</td></tr>
<tr><td>02_설치_안내.pdf</td><td>AI 에 도우미 두 개 만드는 법</td></tr>
<tr><td>03_차시팩도우미_지침_v3.txt</td><td>3단계 · AI 「차시 팩 도우미」 고정 지침</td></tr>
<tr><td>04_레이드용_학습지_틀.docx</td><td>2단계 ✍️ 직접 만들 때 틀</td></tr>
<tr><td>05_예시_학습지_14차시.html · .pdf</td><td>예시 학습지(공통수학2 · 함수) · 학습지 도우미 참고 파일(html)</td></tr>
<tr><td>06_예시_차시팩_14차시.json</td><td>05 로 만든 예시 팩 · 팩 도우미 참고 파일</td></tr>
<tr><td>07_도감_ID_목록.txt</td><td>그림을 직접 고를 때만(보통은 비워 두면 앱이 입혀요)</td></tr></table>
<div class="lic"><b>이용 조건</b> · 만든 이: <b>모두의 던전 · 김찬우</b><br>
이 꾸러미(지침 · 틀 · 예시 · 도감 ID)는 <b>CC BY-NC 4.0</b> — 출처(「모두의 던전 · 김찬우」)를 밝히면 <b>비영리</b>로 자유롭게 쓰고 고쳐 나눌 수 있어요. 판매 · 영리 목적으로는 쓸 수 없어요. 앱 코드 · 그림 · 화면은 포함되지 않아요.<br>
교과서 문제의 저작권은 각 출판사에 있어요. 수업 안에서 쓰고, 공개해서 나눌 때는 숫자를 바꾸거나 직접 만든 문제로 해 주세요.</div>
{FT}</div>'''

setup = f'''<div class="page"><h1>🤖 AI 도우미 설치 안내</h1>
<div class="sub">한 번만 만들어 두면 그다음부터는 파일만 올리고 한 줄로 부탁해요. AI 를 다시 학습시키는 것이 아니라, AI 에 「고정 지침 + 참고 파일」을 저장해 두는 방법이에요.</div>
<h2>어디에 넣나요</h2>
<table><tr><th>AI</th><th>만드는 곳</th><th>고정 지침 칸</th><th>참고 파일 칸</th></tr>
<tr><td>Gemini</td><td>왼쪽 메뉴 「Gem」 → 「새 Gem 만들기」</td><td>「요청 사항(안내)」</td><td>「지식」(파일 추가)</td></tr>
<tr><td>ChatGPT</td><td>「GPT」 → 「만들기」 → 「구성」 (또는 「프로젝트」)</td><td>「지침」</td><td>「지식」(파일 올리기)</td></tr>
<tr><td>Claude</td><td>「프로젝트」 → 「새 프로젝트」</td><td>「프로젝트 지침」</td><td>「프로젝트 지식」(파일)</td></tr></table>
<div class="note">· 메뉴 이름은 AI 회사가 바꿀 수 있어요 — 「지침(안내)을 적는 칸」과 「파일을 올리는 칸」을 찾으면 돼요.<br>
· 위 메뉴가 없으면(무료 계정 등): 새 대화를 열고 지침 글 전체를 첫 메시지로 붙여 넣은 뒤 참고 파일을 같이 올려도 돼요(대화마다 다시).<br>
· .json · .html 파일이 안 올라가면 이름 끝을 <span class="k">.txt</span> 로 바꿔 올리세요(내용은 그대로).</div>
<h2>1. 학습지 도우미</h2>
<ul><li>이름: 「학습지 도우미」 · 고정 지침: <b>01_학습지도우미_지침_v2.txt</b> 글 전체 · 참고 파일: <b>05_예시_학습지_14차시.html</b></li>
<li>쓰는 법: 교과서 쪽 사진(또는 PDF) + 「과목 · 학년 · n차시 · 범위 · 지난 차시」 한 줄 → 「학습지 만들어 줘」</li>
<li>나온 HTML 을 파일로 저장(예: <span class="k">ws09.html</span>) → 브라우저로 열기 → 인쇄 → 「PDF로 저장」 → 정답 표로 숫자 · 정답 확인(선생님 몫)</li>
<li>고칠 곳이 있으면 같은 대화에 「2번 문제 숫자를 ○○ 로」처럼 말하고 다시 받기 · 끊기면 「이어서」</li></ul>
<h2>2. 차시 팩 도우미</h2>
<ul><li>이름: 「차시 팩 도우미」 · 고정 지침: <b>03_차시팩도우미_지침_v3.txt</b> 글 전체 · 참고 파일: <b>06_예시_차시팩_14차시.json · 05_예시_학습지_14차시.pdf · 07_도감_ID_목록.txt</b></li>
<li>쓰는 법: 학습지 PDF 올리기 → 「차시 팩 만들어 줘」 → zip 이 나오면 그대로, JSON 만 나오면 <span class="k">ex09.json</span> 처럼 저장해 학습지 PDF(<span class="k">ex09-worksheet.pdf</span>)와 함께 zip</li>
<li>길어서 끊기면 「이어서」 · 너무 길면 「판 0 만 먼저」 → 확인 → 「판 1 ~ 6 만들어 줘」</li>
<li>앱 올리기에서 「고칠 칸」이 나오면: 「📋 AI 에 붙일 문구 복사」 → 같은 대화에 붙여 넣기 → 고친 팩으로 다시 올리기</li></ul>
<h2>알아 두기</h2>
<ul><li><b>정답 확인은 선생님 몫</b>이에요. 앱 검사기는 꼴과 일부 계산만 봐요. 검산 표에서 「눈으로 확인」 줄을 꼭 보세요.</li>
<li>판 0 = 학습지 그대로(수업 첫 판) · 판 1 ~ 6 = 숫자만 바꾼 판(한 판 더 · 복습 허수아비 · 게시판)이에요.</li>
<li>그림: 몬스터 · 배경은 비워 두면 앱이 던전을 입혀요. 바꾸려면 앱 차시 카드 「🎲 던전」.</li>
<li>영상: 영상 파일 이름을 영어 · 숫자로 바꿔(예: <span class="k">ex09-video1.mp4</span>) 팩 도우미에게 이름과 붙일 칸을 알려 주고 zip 에 같이 넣어요.</li>
<li>AI 에 학생 이름 · 성적 · 사진을 올리지 마세요. 교과서 쪽과 학습지만으로 충분해요.</li></ul>
{FT}</div>'''


def pdf(html_body, out):
    html = f'<!doctype html><html><head><meta charset="utf-8"><style>{CSS}</style></head><body>{html_body}</body></html>'
    with sync_playwright() as p:
        b = p.chromium.launch(); pg = b.new_page(); pg.set_content(html); pg.wait_for_timeout(300)
        over = pg.evaluate("() => { const pg = document.querySelector('.page'), ft = pg.querySelector('.ft').getBoundingClientRect().top; return Math.max(...[...pg.children].filter(e => !e.classList.contains('ft')).map(e => e.getBoundingClientRect().bottom)) - ft }")
        pg.pdf(path=out, format='A4', print_background=True, prefer_css_page_size=True); b.close()
    assert over <= 0 and len(PdfReader(out).pages) == 1, ('넘침', out, over)


pdf(first, os.path.join(KIT, FILES[0])); pdf(setup, os.path.join(KIT, FILES[2]))
have = sorted(f for f in os.listdir(KIT) if f != 'README.md')
assert have == sorted(FILES), ('파일 목록', set(have) ^ set(FILES))
subprocess.run([sys.executable, os.path.join(HERE, 'check_pack.py'), os.path.join(KIT, FILES[7])], check=True)
for f in FILES:  # 공개 범위: 학생 이름 · 비밀 값 낱말이 없는지 (글 파일만)
    if f.endswith(('.txt', '.json', '.html')):
        t = open(os.path.join(KIT, f), encoding='utf8').read()
        assert not any(w in t for w in ('firebase', 'apiKey', 'GDRIVE', '@gmail', '확약서', '미래교육상')), f
with zipfile.ZipFile(OUT, 'w', zipfile.ZIP_DEFLATED) as z:
    for f in FILES: z.write(os.path.join(KIT, f), f)
print('꾸러미', len(FILES), '파일 ·', round(os.path.getsize(OUT) / 1024), 'KB →', OUT)
