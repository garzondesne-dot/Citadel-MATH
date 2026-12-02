# 📦 차시 팩 만들기 꾸러미 v2 (2026-12-02 · 📚 차시팩 #1 · 공개 · CC BY-NC 4.0)
- DECISIONS 2026-12-02 「🛠 차시 만들기 리뉴얼」. 앱 「📦 차시 팩 → 🛠 1단계 📥 꾸러미 받기」 zip 「모두의던전_차시팩_만들기_꾸러미.zip」의 원본 = 이 폴더(README.md 는 zip 에 넣지 않음).
- 옛 판 = `docs/handoff/kit/`(2026-11-17 · 그대로 둠 · 지우지 않음). 손발은 빌드 원본을 이 폴더로 바꾸면 됨.
- 다시 만들기(`docs/handoff/kit-src/`):
  1. `python3 make_pack14_kit.py <드라이브 08 「(14차시) 차시팩_v8_칸분리」 ex14.json> kit-v2/06_예시_차시팩_14차시.json`
  2. `PLAYWRIGHT_BROWSERS_PATH=/opt/pw-browsers python3 gen_ws14_kit.py kit-v2/05_예시_학습지_14차시.pdf` (.html 도)
  3. `PLAYWRIGHT_BROWSERS_PATH=/opt/pw-browsers python3 make_kit.py kit-v2 <출력.zip>` (00 · 02 PDF + 파일 목록 · 예시 팩 검사 · 공개 범위 낱말 검사 + zip)

| 파일 | 무엇 | 11/17 판에서 바뀐 것 |
|---|---|---|
| 00_먼저_읽어요.pdf | 첫 장 1쪽 · 6단계 지도 · 지킬 것 · 파일 · CC BY-NC 4.0 · 만든 이 | txt → PDF · 예시로 5 · 6단계 먼저 해 보기 |
| 01_학습지도우미_지침_v2.txt | 학습지 AI 지침(과목 중립) | 형성평가 ↔ 몬스터 짝 · 풀이 칸 넉넉히(3쪽 가능) · ★ 문제 혼자 읽힘 · 「더 해 보기」 = 몬스터 n · 도전 · 산 단계 순서 · 실제 시험 문항 금지 |
| 02_설치_안내.pdf | Gemini · ChatGPT · Claude 도우미 만들기 1쪽 | .json 안 올라가면 .txt · 판 0 / 판 1 ~ 6 · 길면 두 번에 |
| 03_차시팩도우미_지침_v3.txt | 팩 AI 지침 = PACK-GUIDE 지금 기준 | 판 1 ~ 6 숫자 바꾼 판(옛 「만들지 않음」 바뀜) · sol 필수 · 🧩 혼자 풀림 · 답 하나 · 오답 확인 · links · later · 45분 · 소레이드 S7 · S9 · number 꼴 · 전시 확인 / 생각 열기 칸 따로 |
| 04_레이드용_학습지_틀.docx | 직접 만들 때 틀 | 풀이 칸 넉넉히 한 줄 |
| 05_예시_학습지_14차시.html · .pdf | 14차시 레이드용 v2 · 🔑 열쇠 상자만 뺌 | 10차시(옛 기준 몬스터 4 · 형성평가 6) → 14차시(몬스터 3 · 형성평가 4) |
| 06_예시_차시팩_14차시.json | 14차시 서버 팩 v8 → 입력판 꼴 · id `sample-14`(우리 ex-14 를 덮지 않음) · 판 0 ~ 6 · 126문항 | 11차시 판 0 하나 → 학습지와 같은 차시 · 판 7개 · links |
| 07_도감_ID_목록.txt | 그림 ID | 배경 12곳(14 · 15 · 16 · 17 더함) |
- 검사: 베타 `checkUpload`(1b8c7d8) 고칠 칸 0 · 🎲 그림 없음 = 3칸 「ask」만 · `check_pack.py` 어긋남 0 · 정답 = 14차시 서버 팩 그대로(독립 검산 = `docs/handoff/pool-more` · 혼자 풀림 = `docs/handoff/pack-selfsolve`).
