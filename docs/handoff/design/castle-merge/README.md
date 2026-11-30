# 🏰 성채던전 학습지 합본 (머리 · 2026-11-18)
- 학생용 4쪽(양면 2장): 1 · 2쪽 = 1층 12방 + 2층 11방(서술형 4방 자리 = 「→ 뒷장」) · 3 · 4쪽 = 서술형 7방 소레이드(1층 07 · 11 · 2층 07 · 10 · 3층 15 · 16 · 17).
- 풀이 칸: 각 층 01 ~ 04 = 작게(4 mm · ⑴⑵ 칸에 바로 쓰는 문제는 없음) · 나머지 = 2쪽이 꽉 차는 만큼 자동(지금 18 mm) · 서술형 = 쪽이 꽉 차는 만큼 자동(1 · 2층 27 mm · 3층 45 mm 이상).
- 교사용 = 1층 · 2층 정답표 + 서술형 소레이드 교사용을 이어 붙임(3쪽).
- 만들기: `PLAYWRIGHT_BROWSERS_PATH=/opt/pw-browsers python3 final.py` (gen_merge.py · 설계 방 gen_castle_ws.py · gen_chain_ws.py 의 문항을 그대로 씀 · 성채 팩 = 베타 tools/pack-upload/castle).
- 2쪽 안에는 못 들어감: 풀이 칸 0 · 단계 빼도 글만 2쪽을 넘음(9.3pt).
- (2026-11-30 · 머리) **4층 · 함수** = `gen4.py` (층별 v3 양식 · 2쪽 · 서술형 05 · 12 소레이드 칸 · 그래프 04 · 13 SVG) · 팩 = `python3 -I tools/pack/build_castle4.py /tmp/claude-0/c4/c4.json` 로 먼저 뽑음 → `PLAYWRIGHT_BROWSERS_PATH=/opt/pw-browsers python3 gen4.py 2` · 드라이브 02 「(성채 4층 · 함수) 학습지_학생용_v3.pdf」 · 교사용 = 02 「교사용 정답 (비공개)」.
