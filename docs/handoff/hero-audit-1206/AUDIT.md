# 용사 스프라이트 시트 점검 (읽기 전용 · 2026-12-06 KST)

대상 = 베타 저장소 `citadel-math-test` `public/art/heroes` 중 **게임이 지금 읽는 파일만** (`src/ui/manifest.ts` HERO_HD · `idle8-hd-map.json` · `src/model/hero.ts` AWK_HAVE / AWK_VER / AWK_ART · `hero-data.json`).

- 용사 33명(id 0~33) · 12줄 시트 63장(기본 33 + 각성 30, 각성 로안 = hero-blond-v7) · 숨쉬기 띠(idle8) 63장 · 녹스 빛 띠 1장(측정 제외)
- 칸 3528개 중 그림 있는 칸 2457개 측정 · 칸 256×144 · 화면 = ½ (k=2) · 발 기준선 y=135 (칸 아래 8px)
- 안 쓰는 옛 판 255개(측정 안 함, 개수만) · 없는 파일 0개 · `hero-idle8-pl-v4.webp`(옛 꼬마 숨쉬기)는 IDLE8.on 이지만 34명 모두 HERO_HD 라 실제로 안 쓰임
- 문제 표시 1565건 = 🔴 97 · 🟡 846 · ⚪ 622 (⚪ = 의도된 동작 또는 오탐 확인)

재는 법: 몸 = 알파>128 픽셀을 2px 이어 붙인 가장 큰 덩어리(붙은 무기 · 이펙트 포함) → 상자 · 발끝 · 다리 가운데(아래 30%) · 면적 · 색(3비트 512칸 히스토그램). 기준 = 같은 시트 서기(0줄 1칸). 스크립트 `audit.py` · 결과 `out/frames.json` · `out/issues.json` · `out/sheets.json` · 그림 `png/`.

## 0. 한눈에

| 항목 | 결과 |
|---|---|
| 서기 키(기본 시트) | 33장 중 31장 = 118px · 녹스 109(대검 자세) · 각성 로안 124 |
| 서기 키(각성 시트) | 115~132px (중앙 123) · 마녀 132 · 닌자 130 · 석궁 129 · 글라세 129 · 해골 128 (날개 · 깃털 · 머리 포함) |
| 발끝 | 서 있는 줄(서기 · 걷기 · 힐받기 · 생각) 전부 y=135 · 옛 점검(11/24)의 각성 공격 발끝 +6~8 은 v10 에서 고쳐짐 |
| 반투명(안티에일리어싱) | 알파는 전부 0 또는 255 (가장자리 번짐 없음) |
| 색 수 (한 시트) | 기본 시트 256~75,591 (중앙 967) · 기본 숨쉬기 255~23,765 (중앙 257) · **각성 시트 88,846~169,483 (중앙 142,210)** · 각성 숨쉬기 42,405~68,820 — 사양 64색과 거리가 멀고 **기본(색 줄임)과 각성(색 안 줄임)의 처리 방식이 다름** |
| 도트 격자 | 2×2 · 3×3 블록 맞춤 오차가 모든 시트에서 큼(13~48) → 도트 한 칸 = 시트 1px · 정수배 격자 없음(「가짜 도트」 · 크게 그린 그림을 줄인 것) · 화면은 ½ 로 그려 한 번 더 뭉개짐 |
| 줄별 칸 수 | 모든 시트가 ANIM(4·4·4·1·2·2·2·4·2·2·2·2) 그대로 · 빈 칸 · 넘치는 칸 없음 · 서기 2~4칸은 1칸 복사(cut_v4 의도 · 게임은 숨쉬기 띠를 씀) |

## 1. 요약표 (시트별)

| 용사 | 시트 | 🔴 | 🟡 | a 키 | b 발끝 | c 실루엣 면적 | c 색 | d 숨쉬기 띠↔시트 | d 기본↔각성 키 | e 잘림(몸) | e 잘림(이펙트) | e 가운데 | e 숨쉬기 흔들림 | e 반복 끊김 | a 숨쉬기 키 | c 숨쉬기 띠 색 | 가장 큰 문제 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 녹스 (각성) | hero-dknight-awk-idle8-v9.webp | 9 | 1 | 8 |  |  |  | 1 |  |  |  |  | 1 |  |  |  | 숨쉬기(idle8) 0칸: h=125 (+9%) |
| 타미 (각성) | hero-tamer-awk-idle8-v9.webp | 7 | 4 | 6 |  |  |  | 1 |  |  |  | 1 | 1 | 1 | 1 |  | 숨쉬기(idle8) 2칸: h=131 (+12%) |
| 녹스 | hero-dknight-idle8-v8c.webp | 7 | 2 | 7 |  |  |  | 1 |  |  |  |  | 1 |  |  |  | 숨쉬기(idle8) 1칸: h=121 (+11%) |
| 이그니 (각성) | hero-dragoon-awk-idle8-v9.webp | 5 | 5 | 5 |  |  |  |  |  |  |  | 3 |  | 1 | 1 |  | 숨쉬기(idle8) 3칸: h=134 (+8%) |
| 한수 (각성) | hero-mathboy-awk-v9.webp | 4 | 8 |  |  | 6 |  |  |  | 5 | 1 |  |  |  |  |  | 힐받기 0칸: area -27% |
| 마진 (각성) | hero-merchant-awk-v9.webp | 4 | 3 | 6 |  | 1 |  |  |  |  |  |  |  |  |  |  | 힐받기 0칸: h=102 (-18%) |
| 미지 | hero-mathgirl-v7.webp | 4 | 3 | 5 |  | 2 |  |  |  |  |  |  |  |  |  |  | 힐받기 0칸: h=99 (-16%) |
| 리아넬 (각성) | hero-elf-awk-v9.webp | 4 | 2 | 5 |  | 1 |  |  |  |  |  |  |  |  |  |  | 힐받기 0칸: h=94 (-22%) |
| 아르발 (각성) | hero-crossbow-awk-idle8-v9.webp | 4 | 1 |  |  |  |  |  |  | 4 |  |  |  |  | 1 |  | 숨쉬기(idle8) 3칸: figure (body+attached FX) touches edge T |
| 녹스 | hero-dknight-v8.webp | 3 | 11 | 7 |  | 1 |  |  |  |  |  | 6 |  |  |  |  | 힐 1칸: h=130 (+19%) |
| 셰라 (각성) | hero-dancer-awk-v9.webp | 3 | 8 | 10 |  |  |  |  |  |  |  | 1 |  |  |  |  | 걷기 2칸: h=112 (-9%) |
| 호버 (각성) | hero-drone-awk-v9.webp | 3 | 6 | 9 |  |  |  |  |  |  |  |  |  |  |  |  | 힐받기 0칸: h=100 (-19%) |
| 리라 (각성) | hero-bard-awk-v9.webp | 3 | 4 | 7 |  |  |  |  |  |  |  |  |  |  |  |  | 힐받기 1칸: h=100 (-16%) |
| 미지 (각성) | hero-mathgirl-awk-v9.webp | 3 | 4 | 4 |  | 2 |  |  |  |  |  | 1 |  |  |  |  | 힐받기 0칸: h=103 (-16%) |
| 칸델 | hero-elemental-v7.webp | 3 | 3 | 4 |  | 2 |  |  |  |  |  |  |  |  |  |  | 힐받기 0칸: h=99 (-16%) |
| 한수 | hero-mathboy-v7.webp | 2 | 9 | 3 |  | 6 |  |  |  | 2 |  |  |  |  |  |  | 생각 0칸: area -25% |
| 발도르 (각성) | hero-paladin-awk-v9.webp | 2 | 7 | 5 |  | 3 |  |  |  |  | 1 |  |  |  |  |  | 힐받기 0칸: h=97 (-19%) |
| 칼시 | hero-bone-v7.webp | 2 | 6 | 5 |  | 2 |  |  |  |  | 1 |  |  |  |  |  | 힐받기 0칸: h=99 (-16%) |
| 바르코 (각성) | hero-pirate-awk-v9.webp | 2 | 5 | 4 |  | 3 |  |  |  |  |  |  |  |  |  |  | 생각 0칸: h=96 (-20%) |
| 누아 | hero-witch-v7.webp | 2 | 4 | 5 |  | 1 |  |  |  |  |  |  |  |  |  |  | 힐받기 0칸: h=99 (-16%) |
| 볼트 | hero-mechanic-v7.webp | 2 | 4 | 5 |  | 1 |  |  |  |  |  |  |  |  |  |  | 힐받기 0칸: h=100 (-15%) |
| 에이라 | hero-valkyrie-v7.webp | 2 | 4 | 1 |  | 4 |  |  |  | 1 |  |  |  |  |  |  | 생각 0칸: area -23% |
| 이그니 (각성) | hero-dragoon-awk-v9.webp | 1 | 13 | 7 |  |  |  |  |  | 3 |  | 4 |  |  |  |  | 생각 0칸: h=104 (-16%) |
| 호버 | hero-drone-v11.webp | 1 | 9 | 10 |  |  |  |  |  |  |  |  |  |  |  |  | 힐 0칸: h=91 (-23%) |
| 케라운 | hero-spellblade-v11.webp | 1 | 8 | 5 |  | 1 | 2 |  |  |  |  | 1 |  |  |  |  | 생각 0칸: h=97 (-18%) |
| 하스타 (각성) | hero-lancer-awk-v9.webp | 1 | 7 | 2 |  | 2 |  |  |  |  |  | 4 |  |  |  |  | 힐받기 1칸: area +22% |
| 글라세 | hero-frost-v7.webp | 1 | 6 | 3 |  | 3 |  |  |  | 1 |  |  |  |  |  |  | 생각 0칸: area -22% |
| 누아 (각성) | hero-witch-awk-v9.webp | 1 | 6 | 3 |  | 1 |  |  | 1 | 1 |  |  |  |  |  |  | 헉헉 1칸: figure (body+attached FX) touches edge T |
| 보르간 (각성) | hero-dwarf-awk-v9.webp | 1 | 6 | 2 |  | 1 |  |  |  | 2 | 1 | 1 |  |  |  |  | 힐받기 1칸: figure (body+attached FX) touches edge T |
| 콤파 (각성) | hero-geometry-awk-v9.webp | 1 | 6 | 1 |  | 1 |  |  |  | 1 |  | 4 |  |  |  |  | 생각 1칸: area -23% |
| 케라운 (각성) | hero-spellblade-awk-v9.webp | 1 | 5 | 4 |  | 1 |  |  |  |  |  | 1 |  |  |  |  | 생각 0칸: h=101 (-19%) |
| 루멘 | hero-priest-v7.webp | 1 | 4 | 2 |  |  |  |  |  | 1 | 2 |  |  |  |  |  | 힐 1칸: h=136 (+15%) |
| 볼트 (각성) | hero-mechanic-awk-v9.webp | 1 | 4 | 3 |  | 2 |  |  |  |  |  |  |  |  |  |  | 생각 1칸: area -20% |
| 바루 (각성) | hero-monk-awk-v9.webp | 1 | 3 | 1 |  | 2 |  |  |  | 1 |  |  |  |  |  |  | 힐 1칸: h=136 (+16%) |
| 보르간 | hero-dwarf-v7.webp | 1 | 3 | 3 |  |  |  |  |  | 1 |  |  |  |  |  |  | 힐 1칸: h=136 (+15%) |
| 로안 (각성) | hero-blond-idle8-v7.webp | 1 | 2 | 1 |  |  |  |  |  |  |  |  | 1 |  | 1 |  | 숨쉬기(idle8) 4칸: h=114 (-8%) |
| 하스타 | hero-lancer-v7.webp | 1 | 2 | 2 |  | 1 |  |  |  |  |  |  |  |  |  |  | 힐받기 1칸: area +23% |
| 글라세 | hero-frost-idle8-v7.webp | 1 | 1 |  |  |  |  |  |  |  |  |  | 1 |  | 1 |  | 숨쉬기(idle8) 0칸: legs x range 6.7px |
| 바르코 | hero-pirate-idle8-v7.webp | 1 | 0 |  |  |  |  |  |  |  |  |  | 1 |  |  |  | 숨쉬기(idle8) 0칸: legs x range 6.4px |
| 녹스 (각성) | hero-dknight-awk-v9.webp | 0 | 16 | 6 | 1 |  |  |  |  | 2 |  | 7 |  |  |  |  | 공격 1칸: h=133 (+16%) |
| 시엔 (각성) | hero-ninja-awk-v9.webp | 0 | 12 | 5 |  |  |  |  | 1 |  |  | 5 |  |  |  |  | 공격 1칸: h=116 (-11%) |
| 글라세 (각성) | hero-frost-awk-v9.webp | 0 | 11 | 5 |  |  |  |  | 1 | 1 |  | 3 |  |  |  |  | 공격 1칸: h=114 (-12%) |
| 시엔 (각성) | hero-ninja-awk-idle8-v9.webp | 0 | 9 |  |  |  |  |  |  |  |  | 8 | 1 |  |  |  | 숨쉬기(idle8) 0칸: legs x=118 (-10) |
| 하스타 (각성) | hero-lancer-awk-idle8-v9.webp | 0 | 9 |  |  |  |  |  |  |  |  | 8 |  | 1 |  |  | 숨쉬기(idle8) 0칸: legs x=120 (-8) |
| 리라 | hero-bard-v11.webp | 0 | 8 | 7 |  | 1 |  |  |  |  |  |  |  |  |  |  | 공격 1칸: h=107 (-9%) |
| 시엔 | hero-ninja-v11.webp | 0 | 8 | 7 |  | 1 |  |  |  |  |  |  |  |  |  |  | 공격 1칸: h=108 (-8%) |
| 올드윈 | hero-sage-v7.webp | 0 | 8 | 5 |  | 1 | 1 |  |  | 1 |  |  |  |  |  |  | 공격 0칸: h=128 (+8%) |
| 폴라 | hero-astro-v7.webp | 0 | 8 | 6 |  |  |  |  |  | 2 |  |  |  |  |  |  | 승리 1칸: h=136 (+12%) |
| 핑 | hero-hacker-v11.webp | 0 | 8 | 6 |  | 1 |  |  |  | 1 |  |  |  |  |  |  | 힐 0칸: h=106 (-10%) |
| 로안 (각성) | hero-blond-v7.webp | 0 | 7 | 6 |  | 1 |  |  |  |  |  |  |  |  |  |  | 공격 0칸: h=114 (-8%) |
| 바르코 | hero-pirate-v11.webp | 0 | 7 | 4 |  | 3 |  |  |  |  |  |  |  |  |  |  | 힐받기 0칸: h=107 (-9%) |
| 칼시 (각성) | hero-bone-awk-v10.webp | 0 | 7 | 4 |  | 1 |  |  | 1 |  |  |  |  |  |  |  | 승리 1칸: h=113 (-12%) |
| 콤파 | hero-geometry-v7.webp | 0 | 7 | 5 |  |  | 1 |  |  | 1 |  |  |  |  |  |  | 힐 0칸: h=108 (-8%) |
| 파셀 | hero-alchemist-v7.webp | 0 | 7 | 4 |  | 3 |  |  |  |  |  |  |  |  |  |  | 힐받기 0칸: h=103 (-13%) |
| 로안 | hero-sword-idle8-v7.webp | 0 | 6 |  |  |  |  |  |  |  |  | 4 | 1 |  | 1 |  | 숨쉬기(idle8) 5칸: h 115..124 |
| 리아넬 | hero-elf-v11.webp | 0 | 6 | 5 |  | 1 |  |  |  |  |  |  |  |  |  |  | 힐 0칸: h=101 (-14%) |
| 발도르 (각성) | hero-paladin-awk-idle8-v9.webp | 0 | 6 |  |  |  |  |  |  |  |  | 6 |  |  |  |  | 숨쉬기(idle8) 0칸: legs x=121 (-7) |
| 발도르 | hero-paladin-v11.webp | 0 | 6 | 4 |  | 1 |  |  |  |  | 1 |  |  |  |  |  | 힐받기 0칸: h=101 (-14%) |
| 아르발 (각성) | hero-crossbow-awk-v9.webp | 0 | 6 |  |  | 1 |  |  | 1 | 2 |  | 1 |  |  |  |  | 힐 1칸: area +22% |
| 이그니 | hero-dragoon-v11.webp | 0 | 6 | 5 |  | 1 |  |  |  |  |  |  |  |  |  |  | 승리 0칸: h=131 (+11%) |
| 핑 (각성) | hero-hacker-awk-v9.webp | 0 | 6 | 4 |  | 2 |  |  |  |  |  |  |  |  |  |  | 힐받기 0칸: h=105 (-12%) |
| 루멘 (각성) | hero-priest-awk-v9.webp | 0 | 5 | 2 |  |  |  |  |  | 1 | 2 |  |  |  |  |  | 힐 1칸: h=136 (+10%) |
| 마진 | hero-merchant-v11.webp | 0 | 5 | 4 |  | 1 |  |  |  |  |  |  |  |  |  |  | 힐받기 0칸: h=106 (-10%) |
| 로안 | hero-sword-v7.webp | 0 | 4 | 4 |  |  |  |  |  |  |  |  |  |  |  |  | 공격 2칸: h=108 (-8%) |
| 바루 | hero-monk-v7.webp | 0 | 4 | 2 |  | 1 |  |  |  |  | 1 |  |  |  |  |  | 공격 2칸: h=105 (-11%) |
| 보르간 (각성) | hero-dwarf-awk-idle8-v9.webp | 0 | 4 |  |  |  |  | 1 |  |  |  |  | 1 | 1 | 1 |  | 숨쉬기(idle8) 0칸: h 114..123 |
| 셰라 | hero-dancer-v7.webp | 0 | 4 | 3 |  | 1 |  |  |  |  |  |  |  |  |  |  | 힐받기 0칸: h=107 (-9%) |
| 아바쿠 (각성) | hero-abacus-awk-v9.webp | 0 | 4 | 1 |  | 2 |  |  |  | 1 |  |  |  |  |  |  | 승리 1칸: h=136 (+10%) |
| 아바쿠 | hero-abacus-v7.webp | 0 | 4 | 2 |  | 1 |  |  |  | 1 |  |  |  |  |  |  | 승리 1칸: h=136 (+15%) |
| 에이라 (각성) | hero-valkyrie-awk-v10.webp | 0 | 4 | 1 |  | 2 |  |  |  | 1 |  |  |  |  |  |  | 힐 0칸: h=109 (-9%) |
| 케라운 (각성) | hero-spellblade-awk-idle8-v9.webp | 0 | 4 |  |  |  |  | 1 |  |  |  | 2 | 1 |  |  |  | 숨쉬기(idle8) 0칸: h 122 vs 125 (-2%), feet +0, x -5 |
| 타미 (각성) | hero-tamer-awk-v10.webp | 0 | 4 | 1 |  |  |  |  |  | 1 |  | 2 |  |  |  |  | 힐 1칸: h=127 (+9%) |
| 하스타 | hero-lancer-idle8-v7.webp | 0 | 4 |  |  |  |  |  |  |  |  | 3 | 1 |  |  |  | 숨쉬기(idle8) 3칸: legs x=121 (-7) |
| 케라운 | hero-spellblade-idle8-v7.webp | 0 | 3 |  |  |  |  |  |  |  |  | 1 | 1 |  | 1 |  | 숨쉬기(idle8) 6칸: h 116..125 |
| 콤파 (각성) | hero-geometry-awk-idle8-v9.webp | 0 | 3 |  |  |  |  |  |  |  |  | 1 |  | 1 | 1 |  | 숨쉬기(idle8) 0칸: h 118..129 |
| 타미 | hero-tamer-v7.webp | 0 | 3 | 3 |  |  |  |  |  |  |  |  |  |  |  |  | 공격 0칸: h=107 (-9%) |
| 파셀 (각성) | hero-alchemist-awk-v9.webp | 0 | 3 | 2 |  | 1 |  |  |  |  |  |  |  |  |  |  | 생각 0칸: h=111 (-8%) |
| 글라세 (각성) | hero-frost-awk-idle8-v9.webp | 0 | 2 |  |  |  |  | 1 |  |  |  |  | 1 |  |  |  | 숨쉬기(idle8) 0칸: h 128 vs 129 (-1%), feet +0, x +5 |
| 마진 (각성) | hero-merchant-awk-idle8-v9.webp | 0 | 2 |  |  |  |  |  |  |  |  |  |  | 1 | 1 |  | 숨쉬기(idle8) 0칸: h 119..126 |
| 바르코 (각성) | hero-pirate-awk-idle8-v9.webp | 0 | 2 |  |  |  |  |  |  |  |  |  | 1 |  | 1 |  | 숨쉬기(idle8) 0칸: h 121..129 |
| 볼트 (각성) | hero-mechanic-awk-idle8-v9.webp | 0 | 2 |  |  |  |  |  |  |  |  |  |  | 1 | 1 |  | 숨쉬기(idle8) 0칸: h 119..126 |
| 에이라 (각성) | hero-valkyrie-awk-idle8-v9.webp | 0 | 2 |  |  |  |  |  |  |  |  |  | 1 | 1 |  |  | 숨쉬기(idle8) 0칸: legs x range 4.2px |
| 칼시 (각성) | hero-bone-awk-idle8-v9.webp | 0 | 2 |  |  |  |  | 1 |  |  |  |  | 1 |  |  |  | 숨쉬기(idle8) 0칸: h 121 vs 128 (-5%), feet +0, x +5 |
| 파셀 | hero-alchemist-idle8-v7.webp | 0 | 2 |  |  |  |  |  |  |  |  |  | 1 |  | 1 |  | 숨쉬기(idle8) 1칸: h 117..126 |
| 폴라 (각성) | hero-astro-awk-v9.webp | 0 | 2 | 1 |  |  |  |  |  | 1 |  |  |  |  |  |  | 힐 1칸: h=136 (+10%) |
| 공식 | hero-math-idle8-v7.webp | 0 | 1 |  |  |  |  |  |  |  |  |  | 1 |  |  |  | 숨쉬기(idle8) 0칸: legs x range 3.9px |
| 공식 | hero-math-v7.webp | 0 | 1 | 1 |  |  |  |  |  |  |  |  |  |  |  |  | 힐 1칸: h=129 (+9%) |
| 누아 (각성) | hero-witch-awk-idle8-v9.webp | 0 | 1 |  |  |  |  |  |  |  |  |  |  |  | 1 |  | 숨쉬기(idle8) 3칸: h 125..132 |
| 루멘 | hero-priest-idle8-v7.webp | 0 | 1 |  |  |  |  |  |  |  |  |  |  |  | 1 |  | 숨쉬기(idle8) 0칸: h 118..125 |
| 리라 (각성) | hero-bard-awk-idle8-v9.webp | 0 | 1 |  |  |  |  |  |  |  |  |  |  |  | 1 |  | 숨쉬기(idle8) 0칸: h 120..127 |
| 리라 | hero-bard-idle8-v7.webp | 0 | 1 |  |  |  |  |  |  |  |  |  |  |  | 1 |  | 숨쉬기(idle8) 0칸: h 118..127 |
| 리아넬 (각성) | hero-elf-awk-idle8-v9.webp | 0 | 1 |  |  |  |  |  |  |  |  |  |  |  | 1 |  | 숨쉬기(idle8) 1칸: h 116..123 |
| 미지 | hero-mathgirl-idle8-v7.webp | 0 | 1 |  |  |  |  |  |  |  |  |  | 1 |  |  |  | 숨쉬기(idle8) 0칸: legs x range 4.4px |
| 바루 | hero-monk-idle8-v7.webp | 0 | 1 |  |  |  |  |  |  |  |  |  |  |  | 1 |  | 숨쉬기(idle8) 4칸: h 111..118 |
| 발도르 | hero-paladin-idle8-v7.webp | 0 | 1 |  |  |  |  |  |  |  |  |  |  |  | 1 |  | 숨쉬기(idle8) 1칸: h 117..127 |
| 볼트 | hero-mechanic-idle8-v7.webp | 0 | 1 |  |  |  |  |  |  |  |  |  |  |  | 1 |  | 숨쉬기(idle8) 0칸: h 118..125 |
| 셰라 (각성) | hero-dancer-awk-idle8-v9.webp | 0 | 1 |  |  |  |  |  |  |  |  |  |  |  | 1 |  | 숨쉬기(idle8) 0칸: h 123..131 |
| 셰라 | hero-dancer-idle8-v7.webp | 0 | 1 |  |  |  |  |  |  |  |  |  |  |  | 1 |  | 숨쉬기(idle8) 0칸: h 118..125 |
| 시엔 | hero-ninja-idle8-v7.webp | 0 | 1 |  |  |  |  |  |  |  |  |  |  |  | 1 |  | 숨쉬기(idle8) 0칸: h 118..125 |
| 아르발 | hero-crossbow-v7.webp | 0 | 1 | 1 |  |  |  |  |  |  |  |  |  |  |  |  | 힐 1칸: h=128 (+8%) |
| 아바쿠 | hero-abacus-idle8-v7.webp | 0 | 1 |  |  |  |  |  |  |  |  |  | 1 |  |  |  | 숨쉬기(idle8) 0칸: legs x range 3.8px |
| 올드윈 | hero-sage-idle8-v7.webp | 0 | 1 |  |  |  |  |  |  |  |  |  |  |  | 1 |  | 숨쉬기(idle8) 1칸: h 117..124 |
| 칼시 | hero-bone-idle8-v7.webp | 0 | 1 |  |  |  |  |  |  |  |  |  |  |  | 1 |  | 숨쉬기(idle8) 0칸: h 118..125 |
| 폴라 (각성) | hero-astro-awk-idle8-v9.webp | 0 | 1 |  |  |  |  |  |  |  |  |  | 1 |  |  |  | 숨쉬기(idle8) 0칸: legs x range 5.5px |
| 핑 (각성) | hero-hacker-awk-idle8-v9.webp | 0 | 1 |  |  |  |  |  |  |  |  |  |  | 1 |  |  | 숨쉬기(idle8) 7칸: last→first change 14% vs median step 2% |
| 호버 (각성) | hero-drone-awk-idle8-v9.webp | 0 | 1 |  |  |  |  |  |  |  |  |  |  |  | 1 |  | 숨쉬기(idle8) 0칸: h 122..129 |
| 누아 | hero-witch-idle8-v7.webp | 0 | 0 |  |  |  |  |  |  |  |  |  |  |  |  |  | — |
| 루멘 (각성) | hero-priest-awk-idle8-v9.webp | 0 | 0 |  |  |  |  |  |  |  |  |  |  |  |  |  | — |
| 리아넬 | hero-elf-idle8-v7.webp | 0 | 0 |  |  |  |  |  |  |  |  |  |  |  |  |  | — |
| 마진 | hero-merchant-idle8-v7.webp | 0 | 0 |  |  |  |  |  |  |  |  |  |  |  |  |  | — |
| 미지 (각성) | hero-mathgirl-awk-idle8-v9.webp | 0 | 0 |  |  |  |  |  |  |  |  |  |  |  |  |  | — |
| 바루 (각성) | hero-monk-awk-idle8-v9.webp | 0 | 0 |  |  |  |  |  |  |  |  |  |  |  |  |  | — |
| 보르간 | hero-dwarf-idle8-v7.webp | 0 | 0 |  |  |  |  |  |  |  |  |  |  |  |  |  | — |
| 아르발 | hero-crossbow-idle8-v7.webp | 0 | 0 |  |  |  |  |  |  |  |  |  |  |  |  |  | — |
| 아바쿠 (각성) | hero-abacus-awk-idle8-v9.webp | 0 | 0 |  |  |  |  |  |  |  |  |  |  |  |  |  | — |
| 에이라 | hero-valkyrie-idle8-v7.webp | 0 | 0 |  |  |  |  |  |  |  |  |  |  |  |  |  | — |
| 이그니 | hero-dragoon-idle8-v7.webp | 0 | 0 |  |  |  |  |  |  |  |  |  |  |  |  |  | — |
| 칸델 | hero-elemental-idle8-v7.webp | 0 | 0 |  |  |  |  |  |  |  |  |  |  |  |  |  | — |
| 콤파 | hero-geometry-idle8-v7.webp | 0 | 0 |  |  |  |  |  |  |  |  |  |  |  |  |  | — |
| 타미 | hero-tamer-idle8-v7.webp | 0 | 0 |  |  |  |  |  |  |  |  |  |  |  |  |  | — |
| 파셀 (각성) | hero-alchemist-awk-idle8-v9.webp | 0 | 0 |  |  |  |  |  |  |  |  |  |  |  |  |  | — |
| 폴라 | hero-astro-idle8-v7.webp | 0 | 0 |  |  |  |  |  |  |  |  |  |  |  |  |  | — |
| 핑 | hero-hacker-idle8-v7.webp | 0 | 0 |  |  |  |  |  |  |  |  |  |  |  |  |  | — |
| 한수 (각성) | hero-mathboy-awk-idle8-v9.webp | 0 | 0 |  |  |  |  |  |  |  |  |  |  |  |  |  | — |
| 한수 | hero-mathboy-idle8-v7.webp | 0 | 0 |  |  |  |  |  |  |  |  |  |  |  |  |  | — |
| 호버 | hero-drone-idle8-v7.webp | 0 | 0 |  |  |  |  |  |  |  |  |  |  |  |  |  | — |

(c 머리폭 · e 같은 칸 · e 색 수 는 표에서 뺌 — 아래 5절)

## 2. 문제 목록 (🔴 · 🟡)

| 용사 | 시트 | 동작(줄) | 칸 | 종류 | 잰 값 | 기대 | 심각도 | 메모 |
|---|---|---|---|---|---|---|---|---|
| 리라 (각성) | hero-bard-awk-v9.webp | 생각(10) | 0 | a 키 | h=96 (-19%) | idle h=119 | 🔴 |  |
| 리라 (각성) | hero-bard-awk-v9.webp | 생각(10) | 1 | a 키 | h=99 (-17%) | idle h=119 | 🔴 |  |
| 리라 (각성) | hero-bard-awk-v9.webp | 힐받기(9) | 1 | a 키 | h=100 (-16%) | idle h=119 | 🔴 |  |
| 로안 (각성) | hero-blond-idle8-v7.webp | 숨쉬기(idle8)(0) | 4 | a 키 | h=114 (-8%) | idle h=124 | 🔴 |  |
| 칼시 | hero-bone-v7.webp | 힐받기(9) | 0 | a 키 | h=99 (-16%) | idle h=118 | 🔴 |  |
| 칼시 | hero-bone-v7.webp | 힐받기(9) | 1 | a 키 | h=98 (-17%) | idle h=118 | 🔴 |  |
| 셰라 (각성) | hero-dancer-awk-v9.webp | 걷기(1) | 2 | a 키 | h=112 (-9%) | idle h=123 | 🔴 |  |
| 셰라 (각성) | hero-dancer-awk-v9.webp | 걷기(1) | 3 | a 키 | h=111 (-10%) | idle h=123 | 🔴 |  |
| 셰라 (각성) | hero-dancer-awk-v9.webp | 힐받기(9) | 1 | a 키 | h=103 (-16%) | idle h=123 | 🔴 |  |
| 녹스 (각성) | hero-dknight-awk-idle8-v9.webp | 숨쉬기(idle8)(0) | 0 | a 키 | h=125 (+9%) | idle h=115 | 🔴 |  |
| 녹스 (각성) | hero-dknight-awk-idle8-v9.webp | 숨쉬기(idle8)(0) | 1 | a 키 | h=126 (+10%) | idle h=115 | 🔴 |  |
| 녹스 (각성) | hero-dknight-awk-idle8-v9.webp | 숨쉬기(idle8)(0) | 2 | a 키 | h=126 (+10%) | idle h=115 | 🔴 |  |
| 녹스 (각성) | hero-dknight-awk-idle8-v9.webp | 숨쉬기(idle8)(0) | 3 | a 키 | h=126 (+10%) | idle h=115 | 🔴 |  |
| 녹스 (각성) | hero-dknight-awk-idle8-v9.webp | 숨쉬기(idle8)(0) | 4 | a 키 | h=128 (+11%) | idle h=115 | 🔴 |  |
| 녹스 (각성) | hero-dknight-awk-idle8-v9.webp | 숨쉬기(idle8)(0) | 5 | a 키 | h=129 (+12%) | idle h=115 | 🔴 |  |
| 녹스 (각성) | hero-dknight-awk-idle8-v9.webp | 숨쉬기(idle8)(0) | 6 | a 키 | h=128 (+11%) | idle h=115 | 🔴 |  |
| 녹스 (각성) | hero-dknight-awk-idle8-v9.webp | 숨쉬기(idle8)(0) | 7 | a 키 | h=128 (+11%) | idle h=115 | 🔴 |  |
| 녹스 | hero-dknight-idle8-v8c.webp | 숨쉬기(idle8)(0) | 1 | a 키 | h=121 (+11%) | idle h=109 | 🔴 |  |
| 녹스 | hero-dknight-idle8-v8c.webp | 숨쉬기(idle8)(0) | 2 | a 키 | h=123 (+13%) | idle h=109 | 🔴 |  |
| 녹스 | hero-dknight-idle8-v8c.webp | 숨쉬기(idle8)(0) | 3 | a 키 | h=123 (+13%) | idle h=109 | 🔴 |  |
| 녹스 | hero-dknight-idle8-v8c.webp | 숨쉬기(idle8)(0) | 4 | a 키 | h=123 (+13%) | idle h=109 | 🔴 |  |
| 녹스 | hero-dknight-idle8-v8c.webp | 숨쉬기(idle8)(0) | 5 | a 키 | h=123 (+13%) | idle h=109 | 🔴 |  |
| 녹스 | hero-dknight-idle8-v8c.webp | 숨쉬기(idle8)(0) | 6 | a 키 | h=123 (+13%) | idle h=109 | 🔴 |  |
| 녹스 | hero-dknight-idle8-v8c.webp | 숨쉬기(idle8)(0) | 7 | a 키 | h=123 (+13%) | idle h=109 | 🔴 |  |
| 녹스 | hero-dknight-v8.webp | 힐(6) | 1 | a 키 | h=130 (+19%) | idle h=109 | 🔴 |  |
| 녹스 | hero-dknight-v8.webp | 힐받기(9) | 0 | a 키 | h=126 (+16%) | idle h=109 | 🔴 |  |
| 녹스 | hero-dknight-v8.webp | 힐받기(9) | 1 | a 키 | h=126 (+16%) | idle h=109 | 🔴 |  |
| 이그니 (각성) | hero-dragoon-awk-idle8-v9.webp | 숨쉬기(idle8)(0) | 3 | a 키 | h=134 (+8%) | idle h=124 | 🔴 |  |
| 이그니 (각성) | hero-dragoon-awk-idle8-v9.webp | 숨쉬기(idle8)(0) | 4 | a 키 | h=135 (+9%) | idle h=124 | 🔴 |  |
| 이그니 (각성) | hero-dragoon-awk-idle8-v9.webp | 숨쉬기(idle8)(0) | 5 | a 키 | h=134 (+8%) | idle h=124 | 🔴 |  |
| 이그니 (각성) | hero-dragoon-awk-idle8-v9.webp | 숨쉬기(idle8)(0) | 6 | a 키 | h=134 (+8%) | idle h=124 | 🔴 |  |
| 이그니 (각성) | hero-dragoon-awk-idle8-v9.webp | 숨쉬기(idle8)(0) | 7 | a 키 | h=134 (+8%) | idle h=124 | 🔴 |  |
| 이그니 (각성) | hero-dragoon-awk-v9.webp | 생각(10) | 0 | a 키 | h=104 (-16%) | idle h=124 | 🔴 |  |
| 호버 (각성) | hero-drone-awk-v9.webp | 생각(10) | 0 | a 키 | h=102 (-18%) | idle h=124 | 🔴 |  |
| 호버 (각성) | hero-drone-awk-v9.webp | 힐받기(9) | 0 | a 키 | h=100 (-19%) | idle h=124 | 🔴 |  |
| 호버 (각성) | hero-drone-awk-v9.webp | 힐받기(9) | 1 | a 키 | h=101 (-19%) | idle h=124 | 🔴 |  |
| 호버 | hero-drone-v11.webp | 힐(6) | 0 | a 키 | h=91 (-23%) | idle h=118 | 🔴 |  |
| 보르간 | hero-dwarf-v7.webp | 힐(6) | 1 | a 키 | h=136 (+15%) | idle h=118 | 🔴 |  |
| 칸델 | hero-elemental-v7.webp | 생각(10) | 0 | a 키 | h=95 (-19%) | idle h=118 | 🔴 |  |
| 칸델 | hero-elemental-v7.webp | 생각(10) | 1 | a 키 | h=95 (-19%) | idle h=118 | 🔴 |  |
| 칸델 | hero-elemental-v7.webp | 힐받기(9) | 0 | a 키 | h=99 (-16%) | idle h=118 | 🔴 |  |
| 리아넬 (각성) | hero-elf-awk-v9.webp | 생각(10) | 0 | a 키 | h=93 (-22%) | idle h=120 | 🔴 |  |
| 리아넬 (각성) | hero-elf-awk-v9.webp | 생각(10) | 1 | a 키 | h=93 (-22%) | idle h=120 | 🔴 |  |
| 리아넬 (각성) | hero-elf-awk-v9.webp | 힐받기(9) | 0 | a 키 | h=94 (-22%) | idle h=120 | 🔴 |  |
| 리아넬 (각성) | hero-elf-awk-v9.webp | 힐받기(9) | 1 | a 키 | h=97 (-19%) | idle h=120 | 🔴 |  |
| 미지 (각성) | hero-mathgirl-awk-v9.webp | 생각(10) | 0 | a 키 | h=103 (-16%) | idle h=122 | 🔴 |  |
| 미지 (각성) | hero-mathgirl-awk-v9.webp | 힐받기(9) | 0 | a 키 | h=103 (-16%) | idle h=122 | 🔴 |  |
| 미지 (각성) | hero-mathgirl-awk-v9.webp | 힐받기(9) | 1 | a 키 | h=102 (-16%) | idle h=122 | 🔴 |  |
| 미지 | hero-mathgirl-v7.webp | 생각(10) | 0 | a 키 | h=98 (-17%) | idle h=118 | 🔴 |  |
| 미지 | hero-mathgirl-v7.webp | 생각(10) | 1 | a 키 | h=99 (-16%) | idle h=118 | 🔴 |  |
| 미지 | hero-mathgirl-v7.webp | 힐받기(9) | 0 | a 키 | h=99 (-16%) | idle h=118 | 🔴 |  |
| 미지 | hero-mathgirl-v7.webp | 힐받기(9) | 1 | a 키 | h=99 (-16%) | idle h=118 | 🔴 |  |
| 볼트 | hero-mechanic-v7.webp | 힐받기(9) | 0 | a 키 | h=100 (-15%) | idle h=118 | 🔴 |  |
| 볼트 | hero-mechanic-v7.webp | 힐받기(9) | 1 | a 키 | h=100 (-15%) | idle h=118 | 🔴 |  |
| 마진 (각성) | hero-merchant-awk-v9.webp | 생각(10) | 0 | a 키 | h=103 (-18%) | idle h=125 | 🔴 |  |
| 마진 (각성) | hero-merchant-awk-v9.webp | 생각(10) | 1 | a 키 | h=103 (-18%) | idle h=125 | 🔴 |  |
| 마진 (각성) | hero-merchant-awk-v9.webp | 힐받기(9) | 0 | a 키 | h=102 (-18%) | idle h=125 | 🔴 |  |
| 마진 (각성) | hero-merchant-awk-v9.webp | 힐받기(9) | 1 | a 키 | h=103 (-18%) | idle h=125 | 🔴 |  |
| 바루 (각성) | hero-monk-awk-v9.webp | 힐(6) | 1 | a 키 | h=136 (+16%) | idle h=117 | 🔴 |  |
| 발도르 (각성) | hero-paladin-awk-v9.webp | 힐받기(9) | 0 | a 키 | h=97 (-19%) | idle h=120 | 🔴 |  |
| 발도르 (각성) | hero-paladin-awk-v9.webp | 힐받기(9) | 1 | a 키 | h=98 (-18%) | idle h=120 | 🔴 |  |
| 바르코 (각성) | hero-pirate-awk-v9.webp | 생각(10) | 0 | a 키 | h=96 (-20%) | idle h=120 | 🔴 |  |
| 바르코 (각성) | hero-pirate-awk-v9.webp | 생각(10) | 1 | a 키 | h=92 (-23%) | idle h=120 | 🔴 |  |
| 루멘 | hero-priest-v7.webp | 힐(6) | 1 | a 키 | h=136 (+15%) | idle h=118 | 🔴 |  |
| 케라운 (각성) | hero-spellblade-awk-v9.webp | 생각(10) | 0 | a 키 | h=101 (-19%) | idle h=125 | 🔴 |  |
| 케라운 | hero-spellblade-v11.webp | 생각(10) | 0 | a 키 | h=97 (-18%) | idle h=118 | 🔴 |  |
| 타미 (각성) | hero-tamer-awk-idle8-v9.webp | 숨쉬기(idle8)(0) | 2 | a 키 | h=131 (+12%) | idle h=117 | 🔴 |  |
| 타미 (각성) | hero-tamer-awk-idle8-v9.webp | 숨쉬기(idle8)(0) | 3 | a 키 | h=132 (+13%) | idle h=117 | 🔴 |  |
| 타미 (각성) | hero-tamer-awk-idle8-v9.webp | 숨쉬기(idle8)(0) | 4 | a 키 | h=133 (+14%) | idle h=117 | 🔴 |  |
| 타미 (각성) | hero-tamer-awk-idle8-v9.webp | 숨쉬기(idle8)(0) | 5 | a 키 | h=133 (+14%) | idle h=117 | 🔴 |  |
| 타미 (각성) | hero-tamer-awk-idle8-v9.webp | 숨쉬기(idle8)(0) | 6 | a 키 | h=133 (+14%) | idle h=117 | 🔴 |  |
| 타미 (각성) | hero-tamer-awk-idle8-v9.webp | 숨쉬기(idle8)(0) | 7 | a 키 | h=132 (+13%) | idle h=117 | 🔴 |  |
| 누아 | hero-witch-v7.webp | 힐받기(9) | 0 | a 키 | h=99 (-16%) | idle h=118 | 🔴 |  |
| 누아 | hero-witch-v7.webp | 힐받기(9) | 1 | a 키 | h=99 (-16%) | idle h=118 | 🔴 |  |
| 글라세 | hero-frost-v7.webp | 생각(10) | 0 | c 실루엣 면적 | area -22% | ±20% | 🔴 | silhouette changed while height same |
| 콤파 (각성) | hero-geometry-awk-v9.webp | 생각(10) | 1 | c 실루엣 면적 | area -23% | ±20% | 🔴 | silhouette changed while height same |
| 하스타 (각성) | hero-lancer-awk-v9.webp | 힐받기(9) | 1 | c 실루엣 면적 | area +22% | ±20% | 🔴 | silhouette changed while height same |
| 하스타 | hero-lancer-v7.webp | 힐받기(9) | 1 | c 실루엣 면적 | area +23% | ±20% | 🔴 | silhouette changed while height same |
| 한수 (각성) | hero-mathboy-awk-v9.webp | 생각(10) | 0 | c 실루엣 면적 | area -27% | ±20% | 🔴 | silhouette changed while height same |
| 한수 (각성) | hero-mathboy-awk-v9.webp | 생각(10) | 1 | c 실루엣 면적 | area -20% | ±20% | 🔴 | silhouette changed while height same |
| 한수 (각성) | hero-mathboy-awk-v9.webp | 힐받기(9) | 0 | c 실루엣 면적 | area -27% | ±20% | 🔴 | silhouette changed while height same |
| 한수 (각성) | hero-mathboy-awk-v9.webp | 힐받기(9) | 1 | c 실루엣 면적 | area -20% | ±20% | 🔴 | silhouette changed while height same |
| 한수 | hero-mathboy-v7.webp | 생각(10) | 0 | c 실루엣 면적 | area -25% | ±20% | 🔴 | silhouette changed while height same |
| 한수 | hero-mathboy-v7.webp | 생각(10) | 1 | c 실루엣 면적 | area -22% | ±20% | 🔴 | silhouette changed while height same |
| 볼트 (각성) | hero-mechanic-awk-v9.webp | 생각(10) | 1 | c 실루엣 면적 | area -20% | ±20% | 🔴 | silhouette changed while height same |
| 에이라 | hero-valkyrie-v7.webp | 생각(10) | 0 | c 실루엣 면적 | area -23% | ±20% | 🔴 | silhouette changed while height same |
| 에이라 | hero-valkyrie-v7.webp | 생각(10) | 1 | c 실루엣 면적 | area -22% | ±20% | 🔴 | silhouette changed while height same |
| 녹스 (각성) | hero-dknight-awk-idle8-v9.webp | 숨쉬기(idle8)(0) | 0 | d 숨쉬기 띠↔시트 | h 125 vs 115 (+9%), feet +0, x +15 | same as sheet idle | 🔴 | pops when switching breath ↔ walk/attack |
| 아르발 (각성) | hero-crossbow-awk-idle8-v9.webp | 숨쉬기(idle8)(0) | 3 | e 잘림(몸) | figure (body+attached FX) touches edge T | margin | 🔴 |  |
| 아르발 (각성) | hero-crossbow-awk-idle8-v9.webp | 숨쉬기(idle8)(0) | 4 | e 잘림(몸) | figure (body+attached FX) touches edge T | margin | 🔴 |  |
| 아르발 (각성) | hero-crossbow-awk-idle8-v9.webp | 숨쉬기(idle8)(0) | 5 | e 잘림(몸) | figure (body+attached FX) touches edge T | margin | 🔴 |  |
| 아르발 (각성) | hero-crossbow-awk-idle8-v9.webp | 숨쉬기(idle8)(0) | 6 | e 잘림(몸) | figure (body+attached FX) touches edge T | margin | 🔴 |  |
| 보르간 (각성) | hero-dwarf-awk-v9.webp | 힐받기(9) | 1 | e 잘림(몸) | figure (body+attached FX) touches edge T | margin | 🔴 |  |
| 누아 (각성) | hero-witch-awk-v9.webp | 헉헉(11) | 1 | e 잘림(몸) | figure (body+attached FX) touches edge T | margin | 🔴 |  |
| 글라세 | hero-frost-idle8-v7.webp | 숨쉬기(idle8)(0) | 0 | e 숨쉬기 흔들림 | legs x range 6.7px | ≤3px | 🔴 |  |
| 바르코 | hero-pirate-idle8-v7.webp | 숨쉬기(idle8)(0) | 0 | e 숨쉬기 흔들림 | legs x range 6.4px | ≤3px | 🔴 |  |
| 타미 (각성) | hero-tamer-awk-idle8-v9.webp | 숨쉬기(idle8)(0) | 0 | e 숨쉬기 흔들림 | legs x range 10.6px | ≤3px | 🔴 |  |
| 파셀 | hero-alchemist-idle8-v7.webp | 숨쉬기(idle8)(0) | 1 | a 숨쉬기 키 | h 117..126 | breathing ≤6px | 🟡 |  |
| 리라 (각성) | hero-bard-awk-idle8-v9.webp | 숨쉬기(idle8)(0) | 0 | a 숨쉬기 키 | h 120..127 | breathing ≤6px | 🟡 |  |
| 리라 | hero-bard-idle8-v7.webp | 숨쉬기(idle8)(0) | 0 | a 숨쉬기 키 | h 118..127 | breathing ≤6px | 🟡 |  |
| 로안 (각성) | hero-blond-idle8-v7.webp | 숨쉬기(idle8)(0) | 4 | a 숨쉬기 키 | h 114..125 | breathing ≤6px | 🟡 |  |
| 칼시 | hero-bone-idle8-v7.webp | 숨쉬기(idle8)(0) | 0 | a 숨쉬기 키 | h 118..125 | breathing ≤6px | 🟡 |  |
| 아르발 (각성) | hero-crossbow-awk-idle8-v9.webp | 숨쉬기(idle8)(0) | 1 | a 숨쉬기 키 | h 126..136 | breathing ≤6px | 🟡 |  |
| 셰라 (각성) | hero-dancer-awk-idle8-v9.webp | 숨쉬기(idle8)(0) | 0 | a 숨쉬기 키 | h 123..131 | breathing ≤6px | 🟡 |  |
| 셰라 | hero-dancer-idle8-v7.webp | 숨쉬기(idle8)(0) | 0 | a 숨쉬기 키 | h 118..125 | breathing ≤6px | 🟡 |  |
| 이그니 (각성) | hero-dragoon-awk-idle8-v9.webp | 숨쉬기(idle8)(0) | 0 | a 숨쉬기 키 | h 125..135 | breathing ≤6px | 🟡 |  |
| 호버 (각성) | hero-drone-awk-idle8-v9.webp | 숨쉬기(idle8)(0) | 0 | a 숨쉬기 키 | h 122..129 | breathing ≤6px | 🟡 |  |
| 보르간 (각성) | hero-dwarf-awk-idle8-v9.webp | 숨쉬기(idle8)(0) | 0 | a 숨쉬기 키 | h 114..123 | breathing ≤6px | 🟡 |  |
| 리아넬 (각성) | hero-elf-awk-idle8-v9.webp | 숨쉬기(idle8)(0) | 1 | a 숨쉬기 키 | h 116..123 | breathing ≤6px | 🟡 |  |
| 글라세 | hero-frost-idle8-v7.webp | 숨쉬기(idle8)(0) | 5 | a 숨쉬기 키 | h 113..122 | breathing ≤6px | 🟡 |  |
| 콤파 (각성) | hero-geometry-awk-idle8-v9.webp | 숨쉬기(idle8)(0) | 0 | a 숨쉬기 키 | h 118..129 | breathing ≤6px | 🟡 |  |
| 볼트 (각성) | hero-mechanic-awk-idle8-v9.webp | 숨쉬기(idle8)(0) | 0 | a 숨쉬기 키 | h 119..126 | breathing ≤6px | 🟡 |  |
| 볼트 | hero-mechanic-idle8-v7.webp | 숨쉬기(idle8)(0) | 0 | a 숨쉬기 키 | h 118..125 | breathing ≤6px | 🟡 |  |
| 마진 (각성) | hero-merchant-awk-idle8-v9.webp | 숨쉬기(idle8)(0) | 0 | a 숨쉬기 키 | h 119..126 | breathing ≤6px | 🟡 |  |
| 바루 | hero-monk-idle8-v7.webp | 숨쉬기(idle8)(0) | 4 | a 숨쉬기 키 | h 111..118 | breathing ≤6px | 🟡 |  |
| 시엔 | hero-ninja-idle8-v7.webp | 숨쉬기(idle8)(0) | 0 | a 숨쉬기 키 | h 118..125 | breathing ≤6px | 🟡 |  |
| 발도르 | hero-paladin-idle8-v7.webp | 숨쉬기(idle8)(0) | 1 | a 숨쉬기 키 | h 117..127 | breathing ≤6px | 🟡 |  |
| 바르코 (각성) | hero-pirate-awk-idle8-v9.webp | 숨쉬기(idle8)(0) | 0 | a 숨쉬기 키 | h 121..129 | breathing ≤6px | 🟡 |  |
| 루멘 | hero-priest-idle8-v7.webp | 숨쉬기(idle8)(0) | 0 | a 숨쉬기 키 | h 118..125 | breathing ≤6px | 🟡 |  |
| 올드윈 | hero-sage-idle8-v7.webp | 숨쉬기(idle8)(0) | 1 | a 숨쉬기 키 | h 117..124 | breathing ≤6px | 🟡 |  |
| 케라운 | hero-spellblade-idle8-v7.webp | 숨쉬기(idle8)(0) | 6 | a 숨쉬기 키 | h 116..125 | breathing ≤6px | 🟡 |  |
| 로안 | hero-sword-idle8-v7.webp | 숨쉬기(idle8)(0) | 5 | a 숨쉬기 키 | h 115..124 | breathing ≤6px | 🟡 |  |
| 타미 (각성) | hero-tamer-awk-idle8-v9.webp | 숨쉬기(idle8)(0) | 1 | a 숨쉬기 키 | h 117..133 | breathing ≤6px | 🟡 |  |
| 누아 (각성) | hero-witch-awk-idle8-v9.webp | 숨쉬기(idle8)(0) | 3 | a 숨쉬기 키 | h 125..132 | breathing ≤6px | 🟡 |  |
| 아바쿠 (각성) | hero-abacus-awk-v9.webp | 승리(4) | 1 | a 키 | h=136 (+10%) | idle h=124 | 🟡 |  |
| 아바쿠 | hero-abacus-v7.webp | 승리(4) | 1 | a 키 | h=136 (+15%) | idle h=118 | 🟡 |  |
| 아바쿠 | hero-abacus-v7.webp | 힐(6) | 1 | a 키 | h=133 (+13%) | idle h=118 | 🟡 |  |
| 파셀 (각성) | hero-alchemist-awk-v9.webp | 생각(10) | 0 | a 키 | h=111 (-8%) | idle h=121 | 🟡 |  |
| 파셀 (각성) | hero-alchemist-awk-v9.webp | 생각(10) | 1 | a 키 | h=111 (-8%) | idle h=121 | 🟡 |  |
| 파셀 | hero-alchemist-v7.webp | 생각(10) | 0 | a 키 | h=103 (-13%) | idle h=118 | 🟡 |  |
| 파셀 | hero-alchemist-v7.webp | 생각(10) | 1 | a 키 | h=104 (-12%) | idle h=118 | 🟡 |  |
| 파셀 | hero-alchemist-v7.webp | 힐받기(9) | 0 | a 키 | h=103 (-13%) | idle h=118 | 🟡 |  |
| 파셀 | hero-alchemist-v7.webp | 힐받기(9) | 1 | a 키 | h=103 (-13%) | idle h=118 | 🟡 |  |
| 폴라 (각성) | hero-astro-awk-v9.webp | 힐(6) | 1 | a 키 | h=136 (+10%) | idle h=124 | 🟡 |  |
| 폴라 | hero-astro-v7.webp | 생각(10) | 0 | a 키 | h=110 (-9%) | idle h=121 | 🟡 |  |
| 폴라 | hero-astro-v7.webp | 생각(10) | 1 | a 키 | h=110 (-9%) | idle h=121 | 🟡 |  |
| 폴라 | hero-astro-v7.webp | 승리(4) | 1 | a 키 | h=136 (+12%) | idle h=121 | 🟡 |  |
| 폴라 | hero-astro-v7.webp | 힐(6) | 1 | a 키 | h=136 (+12%) | idle h=121 | 🟡 |  |
| 폴라 | hero-astro-v7.webp | 힐받기(9) | 0 | a 키 | h=110 (-9%) | idle h=121 | 🟡 |  |
| 폴라 | hero-astro-v7.webp | 힐받기(9) | 1 | a 키 | h=109 (-10%) | idle h=121 | 🟡 |  |
| 리라 (각성) | hero-bard-awk-v9.webp | 공격(2) | 1 | a 키 | h=109 (-8%) | idle h=119 | 🟡 |  |
| 리라 (각성) | hero-bard-awk-v9.webp | 승리(4) | 0 | a 키 | h=107 (-10%) | idle h=119 | 🟡 |  |
| 리라 (각성) | hero-bard-awk-v9.webp | 힐(6) | 0 | a 키 | h=105 (-12%) | idle h=119 | 🟡 |  |
| 리라 (각성) | hero-bard-awk-v9.webp | 힐받기(9) | 0 | a 키 | h=104 (-13%) | idle h=119 | 🟡 |  |
| 리라 | hero-bard-v11.webp | 생각(10) | 0 | a 키 | h=106 (-10%) | idle h=118 | 🟡 |  |
| 리라 | hero-bard-v11.webp | 생각(10) | 1 | a 키 | h=106 (-10%) | idle h=118 | 🟡 |  |
| 리라 | hero-bard-v11.webp | 공격(2) | 1 | a 키 | h=107 (-9%) | idle h=118 | 🟡 |  |
| 리라 | hero-bard-v11.webp | 승리(4) | 0 | a 키 | h=105 (-11%) | idle h=118 | 🟡 |  |
| 리라 | hero-bard-v11.webp | 힐(6) | 0 | a 키 | h=101 (-14%) | idle h=118 | 🟡 |  |
| 리라 | hero-bard-v11.webp | 힐받기(9) | 0 | a 키 | h=106 (-10%) | idle h=118 | 🟡 |  |
| 리라 | hero-bard-v11.webp | 힐받기(9) | 1 | a 키 | h=107 (-9%) | idle h=118 | 🟡 |  |
| 로안 (각성) | hero-blond-v7.webp | 생각(10) | 0 | a 키 | h=114 (-8%) | idle h=124 | 🟡 |  |
| 로안 (각성) | hero-blond-v7.webp | 생각(10) | 1 | a 키 | h=114 (-8%) | idle h=124 | 🟡 |  |
| 로안 (각성) | hero-blond-v7.webp | 공격(2) | 0 | a 키 | h=114 (-8%) | idle h=124 | 🟡 |  |
| 로안 (각성) | hero-blond-v7.webp | 공격(2) | 1 | a 키 | h=114 (-8%) | idle h=124 | 🟡 |  |
| 로안 (각성) | hero-blond-v7.webp | 공격(2) | 2 | a 키 | h=112 (-10%) | idle h=124 | 🟡 |  |
| 로안 (각성) | hero-blond-v7.webp | 공격(2) | 3 | a 키 | h=112 (-10%) | idle h=124 | 🟡 |  |
| 칼시 (각성) | hero-bone-awk-v10.webp | 생각(10) | 0 | a 키 | h=112 (-12%) | idle h=128 | 🟡 |  |
| 칼시 (각성) | hero-bone-awk-v10.webp | 승리(4) | 1 | a 키 | h=113 (-12%) | idle h=128 | 🟡 |  |
| 칼시 (각성) | hero-bone-awk-v10.webp | 힐받기(9) | 0 | a 키 | h=115 (-10%) | idle h=128 | 🟡 |  |
| 칼시 (각성) | hero-bone-awk-v10.webp | 힐받기(9) | 1 | a 키 | h=113 (-12%) | idle h=128 | 🟡 |  |
| 칼시 | hero-bone-v7.webp | 생각(10) | 0 | a 키 | h=102 (-14%) | idle h=118 | 🟡 |  |
| 칼시 | hero-bone-v7.webp | 생각(10) | 1 | a 키 | h=102 (-14%) | idle h=118 | 🟡 |  |
| 칼시 | hero-bone-v7.webp | 승리(4) | 1 | a 키 | h=107 (-9%) | idle h=118 | 🟡 |  |
| 아르발 | hero-crossbow-v7.webp | 힐(6) | 1 | a 키 | h=128 (+8%) | idle h=118 | 🟡 |  |
| 셰라 (각성) | hero-dancer-awk-v9.webp | 생각(10) | 0 | a 키 | h=110 (-11%) | idle h=123 | 🟡 |  |
| 셰라 (각성) | hero-dancer-awk-v9.webp | 생각(10) | 1 | a 키 | h=111 (-10%) | idle h=123 | 🟡 |  |
| 셰라 (각성) | hero-dancer-awk-v9.webp | 공격(2) | 1 | a 키 | h=113 (-8%) | idle h=123 | 🟡 |  |
| 셰라 (각성) | hero-dancer-awk-v9.webp | 공격(2) | 2 | a 키 | h=109 (-11%) | idle h=123 | 🟡 |  |
| 셰라 (각성) | hero-dancer-awk-v9.webp | 승리(4) | 0 | a 키 | h=110 (-11%) | idle h=123 | 🟡 |  |
| 셰라 (각성) | hero-dancer-awk-v9.webp | 승리(4) | 1 | a 키 | h=112 (-9%) | idle h=123 | 🟡 |  |
| 셰라 (각성) | hero-dancer-awk-v9.webp | 힐받기(9) | 0 | a 키 | h=106 (-14%) | idle h=123 | 🟡 |  |
| 셰라 | hero-dancer-v7.webp | 생각(10) | 0 | a 키 | h=105 (-11%) | idle h=118 | 🟡 |  |
| 셰라 | hero-dancer-v7.webp | 힐받기(9) | 0 | a 키 | h=107 (-9%) | idle h=118 | 🟡 |  |
| 셰라 | hero-dancer-v7.webp | 힐받기(9) | 1 | a 키 | h=106 (-10%) | idle h=118 | 🟡 |  |
| 녹스 (각성) | hero-dknight-awk-v9.webp | 공격(2) | 1 | a 키 | h=133 (+16%) | idle h=115 | 🟡 |  |
| 녹스 (각성) | hero-dknight-awk-v9.webp | 공격(2) | 2 | a 키 | h=131 (+14%) | idle h=115 | 🟡 |  |
| 녹스 (각성) | hero-dknight-awk-v9.webp | 승리(4) | 1 | a 키 | h=136 (+18%) | idle h=115 | 🟡 |  |
| 녹스 (각성) | hero-dknight-awk-v9.webp | 힐(6) | 1 | a 키 | h=130 (+13%) | idle h=115 | 🟡 |  |
| 녹스 (각성) | hero-dknight-awk-v9.webp | 힐받기(9) | 0 | a 키 | h=130 (+13%) | idle h=115 | 🟡 |  |
| 녹스 (각성) | hero-dknight-awk-v9.webp | 힐받기(9) | 1 | a 키 | h=130 (+13%) | idle h=115 | 🟡 |  |
| 녹스 | hero-dknight-v8.webp | 공격(2) | 0 | a 키 | h=123 (+13%) | idle h=109 | 🟡 |  |
| 녹스 | hero-dknight-v8.webp | 공격(2) | 1 | a 키 | h=130 (+19%) | idle h=109 | 🟡 |  |
| 녹스 | hero-dknight-v8.webp | 공격(2) | 2 | a 키 | h=132 (+21%) | idle h=109 | 🟡 |  |
| 녹스 | hero-dknight-v8.webp | 승리(4) | 1 | a 키 | h=133 (+22%) | idle h=109 | 🟡 |  |
| 이그니 (각성) | hero-dragoon-awk-v9.webp | 생각(10) | 1 | a 키 | h=107 (-14%) | idle h=124 | 🟡 |  |
| 이그니 (각성) | hero-dragoon-awk-v9.webp | 공격(2) | 2 | a 키 | h=113 (-9%) | idle h=124 | 🟡 |  |
| 이그니 (각성) | hero-dragoon-awk-v9.webp | 공격(2) | 3 | a 키 | h=136 (+10%) | idle h=124 | 🟡 |  |
| 이그니 (각성) | hero-dragoon-awk-v9.webp | 승리(4) | 0 | a 키 | h=136 (+10%) | idle h=124 | 🟡 |  |
| 이그니 (각성) | hero-dragoon-awk-v9.webp | 힐받기(9) | 0 | a 키 | h=111 (-10%) | idle h=124 | 🟡 |  |
| 이그니 (각성) | hero-dragoon-awk-v9.webp | 힐받기(9) | 1 | a 키 | h=112 (-10%) | idle h=124 | 🟡 |  |
| 이그니 | hero-dragoon-v11.webp | 생각(10) | 0 | a 키 | h=107 (-9%) | idle h=118 | 🟡 |  |
| 이그니 | hero-dragoon-v11.webp | 생각(10) | 1 | a 키 | h=107 (-9%) | idle h=118 | 🟡 |  |
| 이그니 | hero-dragoon-v11.webp | 승리(4) | 0 | a 키 | h=131 (+11%) | idle h=118 | 🟡 |  |
| 이그니 | hero-dragoon-v11.webp | 힐받기(9) | 0 | a 키 | h=107 (-9%) | idle h=118 | 🟡 |  |
| 이그니 | hero-dragoon-v11.webp | 힐받기(9) | 1 | a 키 | h=106 (-10%) | idle h=118 | 🟡 |  |
| 호버 (각성) | hero-drone-awk-v9.webp | 생각(10) | 1 | a 키 | h=111 (-10%) | idle h=124 | 🟡 |  |
| 호버 (각성) | hero-drone-awk-v9.webp | 공격(2) | 1 | a 키 | h=110 (-11%) | idle h=124 | 🟡 |  |
| 호버 (각성) | hero-drone-awk-v9.webp | 공격(2) | 2 | a 키 | h=108 (-13%) | idle h=124 | 🟡 |  |
| 호버 (각성) | hero-drone-awk-v9.webp | 승리(4) | 0 | a 키 | h=112 (-10%) | idle h=124 | 🟡 |  |
| 호버 (각성) | hero-drone-awk-v9.webp | 힐(6) | 0 | a 키 | h=109 (-12%) | idle h=124 | 🟡 |  |
| 호버 (각성) | hero-drone-awk-v9.webp | 힐(6) | 1 | a 키 | h=106 (-15%) | idle h=124 | 🟡 |  |
| 호버 | hero-drone-v11.webp | 생각(10) | 0 | a 키 | h=106 (-10%) | idle h=118 | 🟡 |  |
| 호버 | hero-drone-v11.webp | 생각(10) | 1 | a 키 | h=105 (-11%) | idle h=118 | 🟡 |  |
| 호버 | hero-drone-v11.webp | 공격(2) | 1 | a 키 | h=104 (-12%) | idle h=118 | 🟡 |  |
| 호버 | hero-drone-v11.webp | 공격(2) | 2 | a 키 | h=102 (-14%) | idle h=118 | 🟡 |  |
| 호버 | hero-drone-v11.webp | 공격(2) | 3 | a 키 | h=107 (-9%) | idle h=118 | 🟡 |  |
| 호버 | hero-drone-v11.webp | 승리(4) | 0 | a 키 | h=105 (-11%) | idle h=118 | 🟡 |  |
| 호버 | hero-drone-v11.webp | 힐(6) | 1 | a 키 | h=104 (-12%) | idle h=118 | 🟡 |  |
| 호버 | hero-drone-v11.webp | 힐받기(9) | 0 | a 키 | h=106 (-10%) | idle h=118 | 🟡 |  |
| 호버 | hero-drone-v11.webp | 힐받기(9) | 1 | a 키 | h=106 (-10%) | idle h=118 | 🟡 |  |
| 보르간 (각성) | hero-dwarf-awk-v9.webp | 힐(6) | 1 | a 키 | h=136 (+11%) | idle h=123 | 🟡 |  |
| 보르간 (각성) | hero-dwarf-awk-v9.webp | 힐받기(9) | 1 | a 키 | h=136 (+11%) | idle h=123 | 🟡 |  |
| 보르간 | hero-dwarf-v7.webp | 힐받기(9) | 0 | a 키 | h=108 (-8%) | idle h=118 | 🟡 |  |
| 보르간 | hero-dwarf-v7.webp | 힐받기(9) | 1 | a 키 | h=129 (+9%) | idle h=118 | 🟡 |  |
| 칸델 | hero-elemental-v7.webp | 힐받기(9) | 1 | a 키 | h=101 (-14%) | idle h=118 | 🟡 |  |
| 리아넬 (각성) | hero-elf-awk-v9.webp | 힐(6) | 0 | a 키 | h=110 (-8%) | idle h=120 | 🟡 |  |
| 리아넬 | hero-elf-v11.webp | 생각(10) | 0 | a 키 | h=106 (-10%) | idle h=118 | 🟡 |  |
| 리아넬 | hero-elf-v11.webp | 생각(10) | 1 | a 키 | h=106 (-10%) | idle h=118 | 🟡 |  |
| 리아넬 | hero-elf-v11.webp | 힐(6) | 0 | a 키 | h=101 (-14%) | idle h=118 | 🟡 |  |
| 리아넬 | hero-elf-v11.webp | 힐받기(9) | 0 | a 키 | h=106 (-10%) | idle h=118 | 🟡 |  |
| 리아넬 | hero-elf-v11.webp | 힐받기(9) | 1 | a 키 | h=106 (-10%) | idle h=118 | 🟡 |  |
| 글라세 (각성) | hero-frost-awk-v9.webp | 생각(10) | 0 | a 키 | h=113 (-12%) | idle h=129 | 🟡 |  |
| 글라세 (각성) | hero-frost-awk-v9.webp | 공격(2) | 1 | a 키 | h=114 (-12%) | idle h=129 | 🟡 |  |
| 글라세 (각성) | hero-frost-awk-v9.webp | 공격(2) | 2 | a 키 | h=113 (-12%) | idle h=129 | 🟡 |  |
| 글라세 (각성) | hero-frost-awk-v9.webp | 힐받기(9) | 0 | a 키 | h=114 (-12%) | idle h=129 | 🟡 |  |
| 글라세 (각성) | hero-frost-awk-v9.webp | 힐받기(9) | 1 | a 키 | h=115 (-11%) | idle h=129 | 🟡 |  |
| 글라세 | hero-frost-v7.webp | 승리(4) | 1 | a 키 | h=133 (+13%) | idle h=118 | 🟡 |  |
| 글라세 | hero-frost-v7.webp | 힐받기(9) | 0 | a 키 | h=107 (-9%) | idle h=118 | 🟡 |  |
| 글라세 | hero-frost-v7.webp | 힐받기(9) | 1 | a 키 | h=107 (-9%) | idle h=118 | 🟡 |  |
| 콤파 (각성) | hero-geometry-awk-v9.webp | 생각(10) | 0 | a 키 | h=110 (-9%) | idle h=121 | 🟡 |  |
| 콤파 | hero-geometry-v7.webp | 생각(10) | 0 | a 키 | h=104 (-12%) | idle h=118 | 🟡 |  |
| 콤파 | hero-geometry-v7.webp | 생각(10) | 1 | a 키 | h=105 (-11%) | idle h=118 | 🟡 |  |
| 콤파 | hero-geometry-v7.webp | 힐(6) | 0 | a 키 | h=108 (-8%) | idle h=118 | 🟡 |  |
| 콤파 | hero-geometry-v7.webp | 힐(6) | 1 | a 키 | h=107 (-9%) | idle h=118 | 🟡 |  |
| 콤파 | hero-geometry-v7.webp | 힐받기(9) | 0 | a 키 | h=108 (-8%) | idle h=118 | 🟡 |  |
| 핑 (각성) | hero-hacker-awk-v9.webp | 생각(10) | 0 | a 키 | h=105 (-12%) | idle h=119 | 🟡 |  |
| 핑 (각성) | hero-hacker-awk-v9.webp | 생각(10) | 1 | a 키 | h=105 (-12%) | idle h=119 | 🟡 |  |
| 핑 (각성) | hero-hacker-awk-v9.webp | 힐받기(9) | 0 | a 키 | h=105 (-12%) | idle h=119 | 🟡 |  |
| 핑 (각성) | hero-hacker-awk-v9.webp | 힐받기(9) | 1 | a 키 | h=108 (-9%) | idle h=119 | 🟡 |  |
| 핑 | hero-hacker-v11.webp | 생각(10) | 0 | a 키 | h=106 (-10%) | idle h=118 | 🟡 |  |
| 핑 | hero-hacker-v11.webp | 생각(10) | 1 | a 키 | h=106 (-10%) | idle h=118 | 🟡 |  |
| 핑 | hero-hacker-v11.webp | 힐(6) | 0 | a 키 | h=106 (-10%) | idle h=118 | 🟡 |  |
| 핑 | hero-hacker-v11.webp | 힐(6) | 1 | a 키 | h=107 (-9%) | idle h=118 | 🟡 |  |
| 핑 | hero-hacker-v11.webp | 힐받기(9) | 0 | a 키 | h=106 (-10%) | idle h=118 | 🟡 |  |
| 핑 | hero-hacker-v11.webp | 힐받기(9) | 1 | a 키 | h=107 (-9%) | idle h=118 | 🟡 |  |
| 하스타 (각성) | hero-lancer-awk-v9.webp | 공격(2) | 1 | a 키 | h=109 (-8%) | idle h=119 | 🟡 |  |
| 하스타 (각성) | hero-lancer-awk-v9.webp | 공격(2) | 2 | a 키 | h=109 (-8%) | idle h=119 | 🟡 |  |
| 하스타 | hero-lancer-v7.webp | 공격(2) | 2 | a 키 | h=108 (-8%) | idle h=118 | 🟡 |  |
| 하스타 | hero-lancer-v7.webp | 힐(6) | 1 | a 키 | h=128 (+8%) | idle h=118 | 🟡 |  |
| 공식 | hero-math-v7.webp | 힐(6) | 1 | a 키 | h=129 (+9%) | idle h=118 | 🟡 |  |
| 한수 | hero-mathboy-v7.webp | 승리(4) | 1 | a 키 | h=135 (+14%) | idle h=118 | 🟡 |  |
| 한수 | hero-mathboy-v7.webp | 힐받기(9) | 0 | a 키 | h=106 (-10%) | idle h=118 | 🟡 |  |
| 한수 | hero-mathboy-v7.webp | 힐받기(9) | 1 | a 키 | h=106 (-10%) | idle h=118 | 🟡 |  |
| 미지 (각성) | hero-mathgirl-awk-v9.webp | 생각(10) | 1 | a 키 | h=106 (-13%) | idle h=122 | 🟡 |  |
| 미지 | hero-mathgirl-v7.webp | 힐(6) | 0 | a 키 | h=108 (-8%) | idle h=118 | 🟡 |  |
| 볼트 (각성) | hero-mechanic-awk-v9.webp | 생각(10) | 0 | a 키 | h=105 (-11%) | idle h=118 | 🟡 |  |
| 볼트 (각성) | hero-mechanic-awk-v9.webp | 힐받기(9) | 0 | a 키 | h=106 (-10%) | idle h=118 | 🟡 |  |
| 볼트 (각성) | hero-mechanic-awk-v9.webp | 힐받기(9) | 1 | a 키 | h=105 (-11%) | idle h=118 | 🟡 |  |
| 볼트 | hero-mechanic-v7.webp | 생각(10) | 0 | a 키 | h=101 (-14%) | idle h=118 | 🟡 |  |
| 볼트 | hero-mechanic-v7.webp | 생각(10) | 1 | a 키 | h=104 (-12%) | idle h=118 | 🟡 |  |
| 볼트 | hero-mechanic-v7.webp | 힐(6) | 0 | a 키 | h=108 (-8%) | idle h=118 | 🟡 |  |
| 마진 (각성) | hero-merchant-awk-v9.webp | 승리(4) | 0 | a 키 | h=114 (-9%) | idle h=125 | 🟡 |  |
| 마진 (각성) | hero-merchant-awk-v9.webp | 승리(4) | 1 | a 키 | h=114 (-9%) | idle h=125 | 🟡 |  |
| 마진 | hero-merchant-v11.webp | 생각(10) | 0 | a 키 | h=106 (-10%) | idle h=118 | 🟡 |  |
| 마진 | hero-merchant-v11.webp | 생각(10) | 1 | a 키 | h=106 (-10%) | idle h=118 | 🟡 |  |
| 마진 | hero-merchant-v11.webp | 힐받기(9) | 0 | a 키 | h=106 (-10%) | idle h=118 | 🟡 |  |
| 마진 | hero-merchant-v11.webp | 힐받기(9) | 1 | a 키 | h=107 (-9%) | idle h=118 | 🟡 |  |
| 바루 | hero-monk-v7.webp | 공격(2) | 2 | a 키 | h=105 (-11%) | idle h=118 | 🟡 |  |
| 바루 | hero-monk-v7.webp | 공격(2) | 3 | a 키 | h=108 (-8%) | idle h=118 | 🟡 |  |
| 시엔 (각성) | hero-ninja-awk-v9.webp | 공격(2) | 1 | a 키 | h=116 (-11%) | idle h=130 | 🟡 |  |
| 시엔 (각성) | hero-ninja-awk-v9.webp | 공격(2) | 2 | a 키 | h=118 (-9%) | idle h=130 | 🟡 |  |
| 시엔 (각성) | hero-ninja-awk-v9.webp | 힐(6) | 0 | a 키 | h=116 (-11%) | idle h=130 | 🟡 |  |
| 시엔 (각성) | hero-ninja-awk-v9.webp | 힐받기(9) | 0 | a 키 | h=117 (-10%) | idle h=130 | 🟡 |  |
| 시엔 (각성) | hero-ninja-awk-v9.webp | 힐받기(9) | 1 | a 키 | h=119 (-8%) | idle h=130 | 🟡 |  |
| 시엔 | hero-ninja-v11.webp | 공격(2) | 1 | a 키 | h=108 (-8%) | idle h=118 | 🟡 |  |
| 시엔 | hero-ninja-v11.webp | 공격(2) | 2 | a 키 | h=108 (-8%) | idle h=118 | 🟡 |  |
| 시엔 | hero-ninja-v11.webp | 공격(2) | 3 | a 키 | h=108 (-8%) | idle h=118 | 🟡 |  |
| 시엔 | hero-ninja-v11.webp | 승리(4) | 1 | a 키 | h=128 (+8%) | idle h=118 | 🟡 |  |
| 시엔 | hero-ninja-v11.webp | 힐(6) | 0 | a 키 | h=104 (-12%) | idle h=118 | 🟡 |  |
| 시엔 | hero-ninja-v11.webp | 힐받기(9) | 0 | a 키 | h=104 (-12%) | idle h=118 | 🟡 |  |
| 시엔 | hero-ninja-v11.webp | 힐받기(9) | 1 | a 키 | h=103 (-13%) | idle h=118 | 🟡 |  |
| 발도르 (각성) | hero-paladin-awk-v9.webp | 생각(10) | 0 | a 키 | h=103 (-14%) | idle h=120 | 🟡 |  |
| 발도르 (각성) | hero-paladin-awk-v9.webp | 생각(10) | 1 | a 키 | h=107 (-11%) | idle h=120 | 🟡 |  |
| 발도르 (각성) | hero-paladin-awk-v9.webp | 공격(2) | 3 | a 키 | h=110 (-8%) | idle h=120 | 🟡 |  |
| 발도르 | hero-paladin-v11.webp | 생각(10) | 0 | a 키 | h=106 (-10%) | idle h=118 | 🟡 |  |
| 발도르 | hero-paladin-v11.webp | 생각(10) | 1 | a 키 | h=106 (-10%) | idle h=118 | 🟡 |  |
| 발도르 | hero-paladin-v11.webp | 힐받기(9) | 0 | a 키 | h=101 (-14%) | idle h=118 | 🟡 |  |
| 발도르 | hero-paladin-v11.webp | 힐받기(9) | 1 | a 키 | h=105 (-11%) | idle h=118 | 🟡 |  |
| 바르코 (각성) | hero-pirate-awk-v9.webp | 힐받기(9) | 0 | a 키 | h=106 (-12%) | idle h=120 | 🟡 |  |
| 바르코 (각성) | hero-pirate-awk-v9.webp | 힐받기(9) | 1 | a 키 | h=104 (-13%) | idle h=120 | 🟡 |  |
| 바르코 | hero-pirate-v11.webp | 생각(10) | 0 | a 키 | h=106 (-10%) | idle h=118 | 🟡 |  |
| 바르코 | hero-pirate-v11.webp | 생각(10) | 1 | a 키 | h=107 (-9%) | idle h=118 | 🟡 |  |
| 바르코 | hero-pirate-v11.webp | 힐받기(9) | 0 | a 키 | h=107 (-9%) | idle h=118 | 🟡 |  |
| 바르코 | hero-pirate-v11.webp | 힐받기(9) | 1 | a 키 | h=106 (-10%) | idle h=118 | 🟡 |  |
| 루멘 (각성) | hero-priest-awk-v9.webp | 힐(6) | 1 | a 키 | h=136 (+10%) | idle h=124 | 🟡 |  |
| 루멘 (각성) | hero-priest-awk-v9.webp | 힐받기(9) | 0 | a 키 | h=135 (+9%) | idle h=124 | 🟡 |  |
| 루멘 | hero-priest-v7.webp | 공격(2) | 1 | a 키 | h=129 (+9%) | idle h=118 | 🟡 |  |
| 올드윈 | hero-sage-v7.webp | 생각(10) | 0 | a 키 | h=102 (-14%) | idle h=118 | 🟡 |  |
| 올드윈 | hero-sage-v7.webp | 생각(10) | 1 | a 키 | h=103 (-13%) | idle h=118 | 🟡 |  |
| 올드윈 | hero-sage-v7.webp | 공격(2) | 0 | a 키 | h=128 (+8%) | idle h=118 | 🟡 |  |
| 올드윈 | hero-sage-v7.webp | 힐받기(9) | 0 | a 키 | h=105 (-11%) | idle h=118 | 🟡 |  |
| 올드윈 | hero-sage-v7.webp | 힐받기(9) | 1 | a 키 | h=104 (-12%) | idle h=118 | 🟡 |  |
| 케라운 (각성) | hero-spellblade-awk-v9.webp | 생각(10) | 1 | a 키 | h=112 (-10%) | idle h=125 | 🟡 |  |
| 케라운 (각성) | hero-spellblade-awk-v9.webp | 힐받기(9) | 0 | a 키 | h=108 (-14%) | idle h=125 | 🟡 |  |
| 케라운 (각성) | hero-spellblade-awk-v9.webp | 힐받기(9) | 1 | a 키 | h=107 (-14%) | idle h=125 | 🟡 |  |
| 케라운 | hero-spellblade-v11.webp | 생각(10) | 1 | a 키 | h=104 (-12%) | idle h=118 | 🟡 |  |
| 케라운 | hero-spellblade-v11.webp | 승리(4) | 1 | a 키 | h=128 (+8%) | idle h=118 | 🟡 |  |
| 케라운 | hero-spellblade-v11.webp | 힐받기(9) | 0 | a 키 | h=104 (-12%) | idle h=118 | 🟡 |  |
| 케라운 | hero-spellblade-v11.webp | 힐받기(9) | 1 | a 키 | h=104 (-12%) | idle h=118 | 🟡 |  |
| 로안 | hero-sword-v7.webp | 생각(10) | 0 | a 키 | h=108 (-8%) | idle h=118 | 🟡 |  |
| 로안 | hero-sword-v7.webp | 공격(2) | 2 | a 키 | h=108 (-8%) | idle h=118 | 🟡 |  |
| 로안 | hero-sword-v7.webp | 공격(2) | 3 | a 키 | h=108 (-8%) | idle h=118 | 🟡 |  |
| 로안 | hero-sword-v7.webp | 힐(6) | 1 | a 키 | h=130 (+10%) | idle h=118 | 🟡 |  |
| 타미 (각성) | hero-tamer-awk-v10.webp | 힐(6) | 1 | a 키 | h=127 (+9%) | idle h=117 | 🟡 |  |
| 타미 | hero-tamer-v7.webp | 공격(2) | 0 | a 키 | h=107 (-9%) | idle h=118 | 🟡 |  |
| 타미 | hero-tamer-v7.webp | 공격(2) | 2 | a 키 | h=108 (-8%) | idle h=118 | 🟡 |  |
| 타미 | hero-tamer-v7.webp | 힐(6) | 1 | a 키 | h=131 (+11%) | idle h=118 | 🟡 |  |
| 에이라 (각성) | hero-valkyrie-awk-v10.webp | 힐(6) | 0 | a 키 | h=109 (-9%) | idle h=120 | 🟡 |  |
| 에이라 | hero-valkyrie-v7.webp | 힐(6) | 0 | a 키 | h=105 (-11%) | idle h=118 | 🟡 |  |
| 누아 (각성) | hero-witch-awk-v9.webp | 힐(6) | 1 | a 키 | h=119 (-10%) | idle h=132 | 🟡 |  |
| 누아 (각성) | hero-witch-awk-v9.webp | 힐받기(9) | 0 | a 키 | h=119 (-10%) | idle h=132 | 🟡 |  |
| 누아 (각성) | hero-witch-awk-v9.webp | 힐받기(9) | 1 | a 키 | h=117 (-11%) | idle h=132 | 🟡 |  |
| 누아 | hero-witch-v7.webp | 생각(10) | 0 | a 키 | h=104 (-12%) | idle h=118 | 🟡 |  |
| 누아 | hero-witch-v7.webp | 생각(10) | 1 | a 키 | h=104 (-12%) | idle h=118 | 🟡 |  |
| 누아 | hero-witch-v7.webp | 승리(4) | 1 | a 키 | h=108 (-8%) | idle h=118 | 🟡 |  |
| 녹스 (각성) | hero-dknight-awk-v9.webp | 공격(2) | 0 | b 발끝 | feet y=116 (-19) | y=135 | 🟡 | jump pose? |
| 아바쿠 (각성) | hero-abacus-awk-v9.webp | 공격(2) | 2 | c 실루엣 면적 | area +27% | ±20% | 🟡 | silhouette changed while height same |
| 아바쿠 (각성) | hero-abacus-awk-v9.webp | 힐(6) | 1 | c 실루엣 면적 | area +28% | ±20% | 🟡 | heal FX (cross/sparkles) attached to body |
| 아바쿠 | hero-abacus-v7.webp | 공격(2) | 2 | c 실루엣 면적 | area +22% | ±20% | 🟡 | silhouette changed while height same |
| 파셀 (각성) | hero-alchemist-awk-v9.webp | 힐(6) | 1 | c 실루엣 면적 | area +34% | ±20% | 🟡 | heal FX (cross/sparkles) attached to body |
| 파셀 | hero-alchemist-v7.webp | 공격(2) | 1 | c 실루엣 면적 | area +35% | ±20% | 🟡 | silhouette changed while height same |
| 파셀 | hero-alchemist-v7.webp | 공격(2) | 2 | c 실루엣 면적 | area +37% | ±20% | 🟡 | silhouette changed while height same |
| 파셀 | hero-alchemist-v7.webp | 힐(6) | 1 | c 실루엣 면적 | area +30% | ±20% | 🟡 | heal FX (cross/sparkles) attached to body |
| 리라 | hero-bard-v11.webp | 공격(2) | 2 | c 실루엣 면적 | area +21% | ±20% | 🟡 | silhouette changed while height same |
| 로안 (각성) | hero-blond-v7.webp | 힐(6) | 1 | c 실루엣 면적 | area +24% | ±20% | 🟡 | heal FX (cross/sparkles) attached to body |
| 칼시 (각성) | hero-bone-awk-v10.webp | 공격(2) | 2 | c 실루엣 면적 | area +21% | ±20% | 🟡 | silhouette changed while height same |
| 칼시 | hero-bone-v7.webp | 공격(2) | 2 | c 실루엣 면적 | area +26% | ±20% | 🟡 | silhouette changed while height same |
| 칼시 | hero-bone-v7.webp | 승리(4) | 0 | c 실루엣 면적 | area +24% | ±20% | 🟡 | silhouette changed while height same |
| 아르발 (각성) | hero-crossbow-awk-v9.webp | 힐(6) | 1 | c 실루엣 면적 | area +22% | ±20% | 🟡 | heal FX (cross/sparkles) attached to body |
| 셰라 | hero-dancer-v7.webp | 힐(6) | 1 | c 실루엣 면적 | area +23% | ±20% | 🟡 | heal FX (cross/sparkles) attached to body |
| 녹스 | hero-dknight-v8.webp | 공격(2) | 3 | c 실루엣 면적 | area +23% | ±20% | 🟡 | silhouette changed while height same |
| 이그니 | hero-dragoon-v11.webp | 힐(6) | 1 | c 실루엣 면적 | area +21% | ±20% | 🟡 | heal FX (cross/sparkles) attached to body |
| 보르간 (각성) | hero-dwarf-awk-v9.webp | 공격(2) | 2 | c 실루엣 면적 | area +22% | ±20% | 🟡 | silhouette changed while height same |
| 칸델 | hero-elemental-v7.webp | 공격(2) | 2 | c 실루엣 면적 | area +33% | ±20% | 🟡 | silhouette changed while height same |
| 칸델 | hero-elemental-v7.webp | 힐(6) | 1 | c 실루엣 면적 | area +27% | ±20% | 🟡 | heal FX (cross/sparkles) attached to body |
| 리아넬 (각성) | hero-elf-awk-v9.webp | 승리(4) | 0 | c 실루엣 면적 | area -22% | ±20% | 🟡 | silhouette changed while height same |
| 리아넬 | hero-elf-v11.webp | 승리(4) | 0 | c 실루엣 면적 | area -27% | ±20% | 🟡 | silhouette changed while height same |
| 글라세 | hero-frost-v7.webp | 공격(2) | 2 | c 실루엣 면적 | area +26% | ±20% | 🟡 | silhouette changed while height same |
| 글라세 | hero-frost-v7.webp | 힐(6) | 1 | c 실루엣 면적 | area +26% | ±20% | 🟡 | heal FX (cross/sparkles) attached to body |
| 핑 (각성) | hero-hacker-awk-v9.webp | 공격(2) | 2 | c 실루엣 면적 | area +36% | ±20% | 🟡 | silhouette changed while height same |
| 핑 (각성) | hero-hacker-awk-v9.webp | 힐(6) | 1 | c 실루엣 면적 | area +45% | ±20% | 🟡 | heal FX (cross/sparkles) attached to body |
| 핑 | hero-hacker-v11.webp | 공격(2) | 2 | c 실루엣 면적 | area +34% | ±20% | 🟡 | silhouette changed while height same |
| 하스타 (각성) | hero-lancer-awk-v9.webp | 힐(6) | 1 | c 실루엣 면적 | area +23% | ±20% | 🟡 | heal FX (cross/sparkles) attached to body |
| 한수 (각성) | hero-mathboy-awk-v9.webp | 공격(2) | 2 | c 실루엣 면적 | area +24% | ±20% | 🟡 | silhouette changed while height same |
| 한수 (각성) | hero-mathboy-awk-v9.webp | 공격(2) | 3 | c 실루엣 면적 | area +24% | ±20% | 🟡 | silhouette changed while height same |
| 한수 | hero-mathboy-v7.webp | 공격(2) | 1 | c 실루엣 면적 | area +26% | ±20% | 🟡 | silhouette changed while height same |
| 한수 | hero-mathboy-v7.webp | 공격(2) | 2 | c 실루엣 면적 | area +31% | ±20% | 🟡 | silhouette changed while height same |
| 한수 | hero-mathboy-v7.webp | 공격(2) | 3 | c 실루엣 면적 | area +35% | ±20% | 🟡 | silhouette changed while height same |
| 한수 | hero-mathboy-v7.webp | 힐(6) | 1 | c 실루엣 면적 | area +34% | ±20% | 🟡 | heal FX (cross/sparkles) attached to body |
| 미지 (각성) | hero-mathgirl-awk-v9.webp | 공격(2) | 1 | c 실루엣 면적 | area +43% | ±20% | 🟡 | silhouette changed while height same |
| 미지 (각성) | hero-mathgirl-awk-v9.webp | 공격(2) | 2 | c 실루엣 면적 | area +22% | ±20% | 🟡 | silhouette changed while height same |
| 미지 | hero-mathgirl-v7.webp | 공격(2) | 1 | c 실루엣 면적 | area +52% | ±20% | 🟡 | silhouette changed while height same |
| 미지 | hero-mathgirl-v7.webp | 공격(2) | 2 | c 실루엣 면적 | area +24% | ±20% | 🟡 | silhouette changed while height same |
| 볼트 (각성) | hero-mechanic-awk-v9.webp | 공격(2) | 2 | c 실루엣 면적 | area +29% | ±20% | 🟡 | silhouette changed while height same |
| 볼트 | hero-mechanic-v7.webp | 공격(2) | 2 | c 실루엣 면적 | area +24% | ±20% | 🟡 | silhouette changed while height same |
| 마진 (각성) | hero-merchant-awk-v9.webp | 힐(6) | 1 | c 실루엣 면적 | area +29% | ±20% | 🟡 | heal FX (cross/sparkles) attached to body |
| 마진 | hero-merchant-v11.webp | 힐(6) | 1 | c 실루엣 면적 | area +31% | ±20% | 🟡 | heal FX (cross/sparkles) attached to body |
| 바루 (각성) | hero-monk-awk-v9.webp | 공격(2) | 1 | c 실루엣 면적 | area +27% | ±20% | 🟡 | silhouette changed while height same |
| 바루 (각성) | hero-monk-awk-v9.webp | 공격(2) | 2 | c 실루엣 면적 | area +26% | ±20% | 🟡 | silhouette changed while height same |
| 바루 | hero-monk-v7.webp | 힐(6) | 1 | c 실루엣 면적 | area +23% | ±20% | 🟡 | heal FX (cross/sparkles) attached to body |
| 시엔 | hero-ninja-v11.webp | 힐(6) | 1 | c 실루엣 면적 | area +21% | ±20% | 🟡 | heal FX (cross/sparkles) attached to body |
| 발도르 (각성) | hero-paladin-awk-v9.webp | 공격(2) | 1 | c 실루엣 면적 | area +22% | ±20% | 🟡 | silhouette changed while height same |
| 발도르 (각성) | hero-paladin-awk-v9.webp | 공격(2) | 2 | c 실루엣 면적 | area +23% | ±20% | 🟡 | silhouette changed while height same |
| 발도르 (각성) | hero-paladin-awk-v9.webp | 힐(6) | 1 | c 실루엣 면적 | area +40% | ±20% | 🟡 | heal FX (cross/sparkles) attached to body |
| 발도르 | hero-paladin-v11.webp | 힐(6) | 1 | c 실루엣 면적 | area +28% | ±20% | 🟡 | heal FX (cross/sparkles) attached to body |
| 바르코 (각성) | hero-pirate-awk-v9.webp | 공격(2) | 1 | c 실루엣 면적 | area +27% | ±20% | 🟡 | silhouette changed while height same |
| 바르코 (각성) | hero-pirate-awk-v9.webp | 공격(2) | 2 | c 실루엣 면적 | area +27% | ±20% | 🟡 | silhouette changed while height same |
| 바르코 (각성) | hero-pirate-awk-v9.webp | 힐(6) | 1 | c 실루엣 면적 | area +34% | ±20% | 🟡 | heal FX (cross/sparkles) attached to body |
| 바르코 | hero-pirate-v11.webp | 공격(2) | 1 | c 실루엣 면적 | area +29% | ±20% | 🟡 | silhouette changed while height same |
| 바르코 | hero-pirate-v11.webp | 공격(2) | 2 | c 실루엣 면적 | area +34% | ±20% | 🟡 | silhouette changed while height same |
| 바르코 | hero-pirate-v11.webp | 힐(6) | 1 | c 실루엣 면적 | area +32% | ±20% | 🟡 | heal FX (cross/sparkles) attached to body |
| 올드윈 | hero-sage-v7.webp | 공격(2) | 2 | c 실루엣 면적 | area +24% | ±20% | 🟡 | silhouette changed while height same |
| 케라운 (각성) | hero-spellblade-awk-v9.webp | 공격(2) | 2 | c 실루엣 면적 | area +21% | ±20% | 🟡 | silhouette changed while height same |
| 케라운 | hero-spellblade-v11.webp | 공격(2) | 2 | c 실루엣 면적 | area +21% | ±20% | 🟡 | silhouette changed while height same |
| 에이라 (각성) | hero-valkyrie-awk-v10.webp | 공격(2) | 1 | c 실루엣 면적 | area +35% | ±20% | 🟡 | silhouette changed while height same |
| 에이라 (각성) | hero-valkyrie-awk-v10.webp | 공격(2) | 2 | c 실루엣 면적 | area +26% | ±20% | 🟡 | silhouette changed while height same |
| 에이라 | hero-valkyrie-v7.webp | 공격(2) | 1 | c 실루엣 면적 | area +38% | ±20% | 🟡 | silhouette changed while height same |
| 에이라 | hero-valkyrie-v7.webp | 공격(2) | 2 | c 실루엣 면적 | area +27% | ±20% | 🟡 | silhouette changed while height same |
| 누아 (각성) | hero-witch-awk-v9.webp | 공격(2) | 2 | c 실루엣 면적 | area +32% | ±20% | 🟡 | silhouette changed while height same |
| 누아 | hero-witch-v7.webp | 공격(2) | 2 | c 실루엣 면적 | area +20% | ±20% | 🟡 | silhouette changed while height same |
| 콤파 | hero-geometry-v7.webp | 힐(6) | 1 | c 색 | big new colors 13%, lost main colors 0% | ≤12% each | 🟡 | FX colors count too |
| 올드윈 | hero-sage-v7.webp | 힐(6) | 1 | c 색 | big new colors 14%, lost main colors 0% | ≤12% each | 🟡 | FX colors count too |
| 케라운 | hero-spellblade-v11.webp | 공격(2) | 1 | c 색 | big new colors 14%, lost main colors 8% | ≤12% each | 🟡 | FX colors count too |
| 케라운 | hero-spellblade-v11.webp | 공격(2) | 2 | c 색 | big new colors 12%, lost main colors 8% | ≤12% each | 🟡 | FX colors count too |
| 칼시 (각성) | hero-bone-awk-v10.webp | 서기(0) | 0 | d 기본↔각성 키 | awk h=128 vs base 118 (+8%), feet +0 | ≈ same | 🟡 | awakening adds wings/hair — check |
| 아르발 (각성) | hero-crossbow-awk-v9.webp | 서기(0) | 0 | d 기본↔각성 키 | awk h=129 vs base 118 (+9%), feet +0 | ≈ same | 🟡 | awakening adds wings/hair — check |
| 글라세 (각성) | hero-frost-awk-v9.webp | 서기(0) | 0 | d 기본↔각성 키 | awk h=129 vs base 118 (+9%), feet +0 | ≈ same | 🟡 | awakening adds wings/hair — check |
| 시엔 (각성) | hero-ninja-awk-v9.webp | 서기(0) | 0 | d 기본↔각성 키 | awk h=130 vs base 118 (+10%), feet +0 | ≈ same | 🟡 | awakening adds wings/hair — check |
| 누아 (각성) | hero-witch-awk-v9.webp | 서기(0) | 0 | d 기본↔각성 키 | awk h=132 vs base 118 (+12%), feet +0 | ≈ same | 🟡 | awakening adds wings/hair — check |
| 칼시 (각성) | hero-bone-awk-v10.webp | 서기(0) | 0 | d 용사 간 키 | idle h=128 (+8%) | median 118 | 🟡 |  |
| 아르발 (각성) | hero-crossbow-awk-v9.webp | 서기(0) | 0 | d 용사 간 키 | idle h=129 (+9%) | median 118 | 🟡 |  |
| 글라세 (각성) | hero-frost-awk-v9.webp | 서기(0) | 0 | d 용사 간 키 | idle h=129 (+9%) | median 118 | 🟡 |  |
| 시엔 (각성) | hero-ninja-awk-v9.webp | 서기(0) | 0 | d 용사 간 키 | idle h=130 (+10%) | median 118 | 🟡 |  |
| 누아 (각성) | hero-witch-awk-v9.webp | 서기(0) | 0 | d 용사 간 키 | idle h=132 (+12%) | median 118 | 🟡 |  |
| 칼시 (각성) | hero-bone-awk-idle8-v9.webp | 숨쉬기(idle8)(0) | 0 | d 숨쉬기 띠↔시트 | h 121 vs 128 (-5%), feet +0, x +5 | same as sheet idle | 🟡 | pops when switching breath ↔ walk/attack |
| 녹스 | hero-dknight-idle8-v8c.webp | 숨쉬기(idle8)(0) | 0 | d 숨쉬기 띠↔시트 | h 117 vs 109 (+7%), feet +0, x +14 | same as sheet idle | 🟡 | pops when switching breath ↔ walk/attack |
| 보르간 (각성) | hero-dwarf-awk-idle8-v9.webp | 숨쉬기(idle8)(0) | 0 | d 숨쉬기 띠↔시트 | h 114 vs 123 (-7%), feet +0, x +1 | same as sheet idle | 🟡 | pops when switching breath ↔ walk/attack |
| 글라세 (각성) | hero-frost-awk-idle8-v9.webp | 숨쉬기(idle8)(0) | 0 | d 숨쉬기 띠↔시트 | h 128 vs 129 (-1%), feet +0, x +5 | same as sheet idle | 🟡 | pops when switching breath ↔ walk/attack |
| 케라운 (각성) | hero-spellblade-awk-idle8-v9.webp | 숨쉬기(idle8)(0) | 0 | d 숨쉬기 띠↔시트 | h 122 vs 125 (-2%), feet +0, x -5 | same as sheet idle | 🟡 | pops when switching breath ↔ walk/attack |
| 타미 (각성) | hero-tamer-awk-idle8-v9.webp | 숨쉬기(idle8)(0) | 0 | d 숨쉬기 띠↔시트 | h 119 vs 117 (+2%), feet +0, x +11 | same as sheet idle | 🟡 | pops when switching breath ↔ walk/attack |
| 아르발 (각성) | hero-crossbow-awk-v9.webp | 서기(0) | 1 | e 가운데 | legs x=122 (-6) | x=128 | 🟡 |  |
| 셰라 (각성) | hero-dancer-awk-v9.webp | 걷기(1) | 3 | e 가운데 | legs x=120 (-8) | x=128 | 🟡 |  |
| 녹스 (각성) | hero-dknight-awk-v9.webp | 서기(0) | 0 | e 가운데 | legs x=112 (-16) | x=128 | 🟡 |  |
| 녹스 (각성) | hero-dknight-awk-v9.webp | 서기(0) | 1 | e 가운데 | legs x=110 (-18) | x=128 | 🟡 |  |
| 녹스 (각성) | hero-dknight-awk-v9.webp | 서기(0) | 2 | e 가운데 | legs x=110 (-18) | x=128 | 🟡 |  |
| 녹스 (각성) | hero-dknight-awk-v9.webp | 서기(0) | 3 | e 가운데 | legs x=109 (-19) | x=128 | 🟡 |  |
| 녹스 (각성) | hero-dknight-awk-v9.webp | 걷기(1) | 0 | e 가운데 | legs x=114 (-14) | x=128 | 🟡 |  |
| 녹스 (각성) | hero-dknight-awk-v9.webp | 걷기(1) | 2 | e 가운데 | legs x=117 (-11) | x=128 | 🟡 |  |
| 녹스 (각성) | hero-dknight-awk-v9.webp | 걷기(1) | 3 | e 가운데 | legs x=113 (-15) | x=128 | 🟡 |  |
| 녹스 | hero-dknight-v8.webp | 서기(0) | 0 | e 가운데 | legs x=116 (-12) | x=128 | 🟡 |  |
| 녹스 | hero-dknight-v8.webp | 서기(0) | 1 | e 가운데 | legs x=114 (-14) | x=128 | 🟡 |  |
| 녹스 | hero-dknight-v8.webp | 서기(0) | 2 | e 가운데 | legs x=116 (-12) | x=128 | 🟡 |  |
| 녹스 | hero-dknight-v8.webp | 서기(0) | 3 | e 가운데 | legs x=116 (-12) | x=128 | 🟡 |  |
| 녹스 | hero-dknight-v8.webp | 걷기(1) | 0 | e 가운데 | legs x=118 (-10) | x=128 | 🟡 |  |
| 녹스 | hero-dknight-v8.webp | 걷기(1) | 3 | e 가운데 | legs x=122 (-6) | x=128 | 🟡 |  |
| 이그니 (각성) | hero-dragoon-awk-idle8-v9.webp | 숨쉬기(idle8)(0) | 2 | e 가운데 | legs x=121 (-7) | x=128 | 🟡 |  |
| 이그니 (각성) | hero-dragoon-awk-idle8-v9.webp | 숨쉬기(idle8)(0) | 3 | e 가운데 | legs x=122 (-6) | x=128 | 🟡 |  |
| 이그니 (각성) | hero-dragoon-awk-idle8-v9.webp | 숨쉬기(idle8)(0) | 4 | e 가운데 | legs x=122 (-6) | x=128 | 🟡 |  |
| 이그니 (각성) | hero-dragoon-awk-v9.webp | 서기(0) | 0 | e 가운데 | legs x=122 (-6) | x=128 | 🟡 |  |
| 이그니 (각성) | hero-dragoon-awk-v9.webp | 서기(0) | 1 | e 가운데 | legs x=121 (-7) | x=128 | 🟡 |  |
| 이그니 (각성) | hero-dragoon-awk-v9.webp | 서기(0) | 3 | e 가운데 | legs x=121 (-7) | x=128 | 🟡 |  |
| 이그니 (각성) | hero-dragoon-awk-v9.webp | 걷기(1) | 3 | e 가운데 | legs x=120 (-8) | x=128 | 🟡 |  |
| 보르간 (각성) | hero-dwarf-awk-v9.webp | 걷기(1) | 2 | e 가운데 | legs x=135 (+7) | x=128 | 🟡 |  |
| 글라세 (각성) | hero-frost-awk-v9.webp | 서기(0) | 0 | e 가운데 | legs x=120 (-8) | x=128 | 🟡 |  |
| 글라세 (각성) | hero-frost-awk-v9.webp | 서기(0) | 1 | e 가운데 | legs x=121 (-7) | x=128 | 🟡 |  |
| 글라세 (각성) | hero-frost-awk-v9.webp | 서기(0) | 3 | e 가운데 | legs x=122 (-6) | x=128 | 🟡 |  |
| 콤파 (각성) | hero-geometry-awk-idle8-v9.webp | 숨쉬기(idle8)(0) | 7 | e 가운데 | legs x=122 (-6) | x=128 | 🟡 |  |
| 콤파 (각성) | hero-geometry-awk-v9.webp | 서기(0) | 0 | e 가운데 | legs x=120 (-8) | x=128 | 🟡 |  |
| 콤파 (각성) | hero-geometry-awk-v9.webp | 서기(0) | 1 | e 가운데 | legs x=121 (-7) | x=128 | 🟡 |  |
| 콤파 (각성) | hero-geometry-awk-v9.webp | 서기(0) | 2 | e 가운데 | legs x=121 (-7) | x=128 | 🟡 |  |
| 콤파 (각성) | hero-geometry-awk-v9.webp | 서기(0) | 3 | e 가운데 | legs x=122 (-6) | x=128 | 🟡 |  |
| 하스타 (각성) | hero-lancer-awk-idle8-v9.webp | 숨쉬기(idle8)(0) | 0 | e 가운데 | legs x=120 (-8) | x=128 | 🟡 |  |
| 하스타 (각성) | hero-lancer-awk-idle8-v9.webp | 숨쉬기(idle8)(0) | 1 | e 가운데 | legs x=120 (-8) | x=128 | 🟡 |  |
| 하스타 (각성) | hero-lancer-awk-idle8-v9.webp | 숨쉬기(idle8)(0) | 2 | e 가운데 | legs x=119 (-9) | x=128 | 🟡 |  |
| 하스타 (각성) | hero-lancer-awk-idle8-v9.webp | 숨쉬기(idle8)(0) | 3 | e 가운데 | legs x=119 (-9) | x=128 | 🟡 |  |
| 하스타 (각성) | hero-lancer-awk-idle8-v9.webp | 숨쉬기(idle8)(0) | 4 | e 가운데 | legs x=119 (-9) | x=128 | 🟡 |  |
| 하스타 (각성) | hero-lancer-awk-idle8-v9.webp | 숨쉬기(idle8)(0) | 5 | e 가운데 | legs x=119 (-9) | x=128 | 🟡 |  |
| 하스타 (각성) | hero-lancer-awk-idle8-v9.webp | 숨쉬기(idle8)(0) | 6 | e 가운데 | legs x=119 (-9) | x=128 | 🟡 |  |
| 하스타 (각성) | hero-lancer-awk-idle8-v9.webp | 숨쉬기(idle8)(0) | 7 | e 가운데 | legs x=118 (-10) | x=128 | 🟡 |  |
| 하스타 (각성) | hero-lancer-awk-v9.webp | 서기(0) | 2 | e 가운데 | legs x=121 (-7) | x=128 | 🟡 |  |
| 하스타 (각성) | hero-lancer-awk-v9.webp | 걷기(1) | 0 | e 가운데 | legs x=121 (-7) | x=128 | 🟡 |  |
| 하스타 (각성) | hero-lancer-awk-v9.webp | 걷기(1) | 1 | e 가운데 | legs x=120 (-8) | x=128 | 🟡 |  |
| 하스타 (각성) | hero-lancer-awk-v9.webp | 걷기(1) | 3 | e 가운데 | legs x=117 (-11) | x=128 | 🟡 |  |
| 하스타 | hero-lancer-idle8-v7.webp | 숨쉬기(idle8)(0) | 3 | e 가운데 | legs x=121 (-7) | x=128 | 🟡 |  |
| 하스타 | hero-lancer-idle8-v7.webp | 숨쉬기(idle8)(0) | 4 | e 가운데 | legs x=121 (-7) | x=128 | 🟡 |  |
| 하스타 | hero-lancer-idle8-v7.webp | 숨쉬기(idle8)(0) | 5 | e 가운데 | legs x=120 (-8) | x=128 | 🟡 |  |
| 미지 (각성) | hero-mathgirl-awk-v9.webp | 걷기(1) | 0 | e 가운데 | legs x=121 (-7) | x=128 | 🟡 |  |
| 시엔 (각성) | hero-ninja-awk-idle8-v9.webp | 숨쉬기(idle8)(0) | 0 | e 가운데 | legs x=118 (-10) | x=128 | 🟡 |  |
| 시엔 (각성) | hero-ninja-awk-idle8-v9.webp | 숨쉬기(idle8)(0) | 1 | e 가운데 | legs x=117 (-11) | x=128 | 🟡 |  |
| 시엔 (각성) | hero-ninja-awk-idle8-v9.webp | 숨쉬기(idle8)(0) | 2 | e 가운데 | legs x=117 (-11) | x=128 | 🟡 |  |
| 시엔 (각성) | hero-ninja-awk-idle8-v9.webp | 숨쉬기(idle8)(0) | 3 | e 가운데 | legs x=117 (-11) | x=128 | 🟡 |  |
| 시엔 (각성) | hero-ninja-awk-idle8-v9.webp | 숨쉬기(idle8)(0) | 4 | e 가운데 | legs x=120 (-8) | x=128 | 🟡 |  |
| 시엔 (각성) | hero-ninja-awk-idle8-v9.webp | 숨쉬기(idle8)(0) | 5 | e 가운데 | legs x=119 (-9) | x=128 | 🟡 |  |
| 시엔 (각성) | hero-ninja-awk-idle8-v9.webp | 숨쉬기(idle8)(0) | 6 | e 가운데 | legs x=119 (-9) | x=128 | 🟡 |  |
| 시엔 (각성) | hero-ninja-awk-idle8-v9.webp | 숨쉬기(idle8)(0) | 7 | e 가운데 | legs x=120 (-8) | x=128 | 🟡 |  |
| 시엔 (각성) | hero-ninja-awk-v9.webp | 서기(0) | 0 | e 가운데 | legs x=118 (-10) | x=128 | 🟡 |  |
| 시엔 (각성) | hero-ninja-awk-v9.webp | 서기(0) | 1 | e 가운데 | legs x=117 (-11) | x=128 | 🟡 |  |
| 시엔 (각성) | hero-ninja-awk-v9.webp | 서기(0) | 2 | e 가운데 | legs x=116 (-12) | x=128 | 🟡 |  |
| 시엔 (각성) | hero-ninja-awk-v9.webp | 서기(0) | 3 | e 가운데 | legs x=118 (-10) | x=128 | 🟡 |  |
| 시엔 (각성) | hero-ninja-awk-v9.webp | 걷기(1) | 0 | e 가운데 | legs x=118 (-10) | x=128 | 🟡 |  |
| 발도르 (각성) | hero-paladin-awk-idle8-v9.webp | 숨쉬기(idle8)(0) | 0 | e 가운데 | legs x=121 (-7) | x=128 | 🟡 |  |
| 발도르 (각성) | hero-paladin-awk-idle8-v9.webp | 숨쉬기(idle8)(0) | 1 | e 가운데 | legs x=121 (-7) | x=128 | 🟡 |  |
| 발도르 (각성) | hero-paladin-awk-idle8-v9.webp | 숨쉬기(idle8)(0) | 2 | e 가운데 | legs x=122 (-6) | x=128 | 🟡 |  |
| 발도르 (각성) | hero-paladin-awk-idle8-v9.webp | 숨쉬기(idle8)(0) | 3 | e 가운데 | legs x=121 (-7) | x=128 | 🟡 |  |
| 발도르 (각성) | hero-paladin-awk-idle8-v9.webp | 숨쉬기(idle8)(0) | 4 | e 가운데 | legs x=122 (-6) | x=128 | 🟡 |  |
| 발도르 (각성) | hero-paladin-awk-idle8-v9.webp | 숨쉬기(idle8)(0) | 5 | e 가운데 | legs x=121 (-7) | x=128 | 🟡 |  |
| 케라운 (각성) | hero-spellblade-awk-idle8-v9.webp | 숨쉬기(idle8)(0) | 0 | e 가운데 | legs x=121 (-7) | x=128 | 🟡 |  |
| 케라운 (각성) | hero-spellblade-awk-idle8-v9.webp | 숨쉬기(idle8)(0) | 1 | e 가운데 | legs x=120 (-8) | x=128 | 🟡 |  |
| 케라운 (각성) | hero-spellblade-awk-v9.webp | 걷기(1) | 3 | e 가운데 | legs x=121 (-7) | x=128 | 🟡 |  |
| 케라운 | hero-spellblade-idle8-v7.webp | 숨쉬기(idle8)(0) | 2 | e 가운데 | legs x=121 (-7) | x=128 | 🟡 |  |
| 케라운 | hero-spellblade-v11.webp | 걷기(1) | 1 | e 가운데 | legs x=135 (+7) | x=128 | 🟡 |  |
| 로안 | hero-sword-idle8-v7.webp | 숨쉬기(idle8)(0) | 3 | e 가운데 | legs x=122 (-6) | x=128 | 🟡 |  |
| 로안 | hero-sword-idle8-v7.webp | 숨쉬기(idle8)(0) | 4 | e 가운데 | legs x=121 (-7) | x=128 | 🟡 |  |
| 로안 | hero-sword-idle8-v7.webp | 숨쉬기(idle8)(0) | 5 | e 가운데 | legs x=122 (-6) | x=128 | 🟡 |  |
| 로안 | hero-sword-idle8-v7.webp | 숨쉬기(idle8)(0) | 6 | e 가운데 | legs x=121 (-7) | x=128 | 🟡 |  |
| 타미 (각성) | hero-tamer-awk-idle8-v9.webp | 숨쉬기(idle8)(0) | 0 | e 가운데 | legs x=135 (+7) | x=128 | 🟡 |  |
| 타미 (각성) | hero-tamer-awk-v10.webp | 걷기(1) | 1 | e 가운데 | legs x=140 (+12) | x=128 | 🟡 |  |
| 타미 (각성) | hero-tamer-awk-v10.webp | 걷기(1) | 3 | e 가운데 | legs x=135 (+7) | x=128 | 🟡 |  |
| 아바쿠 (각성) | hero-abacus-awk-v9.webp | 승리(4) | 1 | e 잘림(몸) | figure (body+attached FX) touches edge T | margin | 🟡 | attached FX/weapon may be what is cut |
| 아바쿠 | hero-abacus-v7.webp | 승리(4) | 1 | e 잘림(몸) | figure (body+attached FX) touches edge T | margin | 🟡 | attached FX/weapon may be what is cut |
| 폴라 (각성) | hero-astro-awk-v9.webp | 힐(6) | 1 | e 잘림(몸) | figure (body+attached FX) touches edge T | margin | 🟡 | attached FX/weapon may be what is cut |
| 폴라 | hero-astro-v7.webp | 승리(4) | 1 | e 잘림(몸) | figure (body+attached FX) touches edge T | margin | 🟡 | attached FX/weapon may be what is cut |
| 폴라 | hero-astro-v7.webp | 힐(6) | 1 | e 잘림(몸) | figure (body+attached FX) touches edge T | margin | 🟡 | attached FX/weapon may be what is cut |
| 아르발 (각성) | hero-crossbow-awk-v9.webp | 공격(2) | 2 | e 잘림(몸) | figure (body+attached FX) touches edge R | margin | 🟡 | attached FX/weapon may be what is cut |
| 아르발 (각성) | hero-crossbow-awk-v9.webp | 힐(6) | 1 | e 잘림(몸) | figure (body+attached FX) touches edge T | margin | 🟡 | attached FX/weapon may be what is cut |
| 녹스 (각성) | hero-dknight-awk-v9.webp | 공격(2) | 0 | e 잘림(몸) | figure (body+attached FX) touches edge T | margin | 🟡 | attached FX/weapon may be what is cut |
| 녹스 (각성) | hero-dknight-awk-v9.webp | 승리(4) | 1 | e 잘림(몸) | figure (body+attached FX) touches edge T | margin | 🟡 | attached FX/weapon may be what is cut |
| 이그니 (각성) | hero-dragoon-awk-v9.webp | 공격(2) | 2 | e 잘림(몸) | figure (body+attached FX) touches edge R | margin | 🟡 | attached FX/weapon may be what is cut |
| 이그니 (각성) | hero-dragoon-awk-v9.webp | 공격(2) | 3 | e 잘림(몸) | figure (body+attached FX) touches edge T | margin | 🟡 | attached FX/weapon may be what is cut |
| 이그니 (각성) | hero-dragoon-awk-v9.webp | 승리(4) | 0 | e 잘림(몸) | figure (body+attached FX) touches edge T | margin | 🟡 | attached FX/weapon may be what is cut |
| 보르간 (각성) | hero-dwarf-awk-v9.webp | 힐(6) | 1 | e 잘림(몸) | figure (body+attached FX) touches edge T | margin | 🟡 | attached FX/weapon may be what is cut |
| 보르간 | hero-dwarf-v7.webp | 힐(6) | 1 | e 잘림(몸) | figure (body+attached FX) touches edge T | margin | 🟡 | attached FX/weapon may be what is cut |
| 글라세 (각성) | hero-frost-awk-v9.webp | 공격(2) | 2 | e 잘림(몸) | figure (body+attached FX) touches edge R | margin | 🟡 | attached FX/weapon may be what is cut |
| 글라세 | hero-frost-v7.webp | 공격(2) | 2 | e 잘림(몸) | figure (body+attached FX) touches edge R | margin | 🟡 | attached FX/weapon may be what is cut |
| 콤파 (각성) | hero-geometry-awk-v9.webp | 공격(2) | 1 | e 잘림(몸) | figure (body+attached FX) touches edge R | margin | 🟡 | attached FX/weapon may be what is cut |
| 콤파 | hero-geometry-v7.webp | 공격(2) | 1 | e 잘림(몸) | figure (body+attached FX) touches edge R | margin | 🟡 | attached FX/weapon may be what is cut |
| 핑 | hero-hacker-v11.webp | 공격(2) | 2 | e 잘림(몸) | figure (body+attached FX) touches edge R | margin | 🟡 | attached FX/weapon may be what is cut |
| 한수 (각성) | hero-mathboy-awk-v9.webp | 공격(2) | 1 | e 잘림(몸) | figure (body+attached FX) touches edge R | margin | 🟡 | attached FX/weapon may be what is cut |
| 한수 (각성) | hero-mathboy-awk-v9.webp | 공격(2) | 2 | e 잘림(몸) | figure (body+attached FX) touches edge R | margin | 🟡 | attached FX/weapon may be what is cut |
| 한수 (각성) | hero-mathboy-awk-v9.webp | 공격(2) | 3 | e 잘림(몸) | figure (body+attached FX) touches edge R | margin | 🟡 | attached FX/weapon may be what is cut |
| 한수 (각성) | hero-mathboy-awk-v9.webp | 승리(4) | 1 | e 잘림(몸) | figure (body+attached FX) touches edge T | margin | 🟡 | attached FX/weapon may be what is cut |
| 한수 (각성) | hero-mathboy-awk-v9.webp | 힐(6) | 1 | e 잘림(몸) | figure (body+attached FX) touches edge T | margin | 🟡 | attached FX/weapon may be what is cut |
| 한수 | hero-mathboy-v7.webp | 공격(2) | 2 | e 잘림(몸) | figure (body+attached FX) touches edge R | margin | 🟡 | attached FX/weapon may be what is cut |
| 한수 | hero-mathboy-v7.webp | 공격(2) | 3 | e 잘림(몸) | figure (body+attached FX) touches edge R | margin | 🟡 | attached FX/weapon may be what is cut |
| 바루 (각성) | hero-monk-awk-v9.webp | 힐(6) | 1 | e 잘림(몸) | figure (body+attached FX) touches edge T | margin | 🟡 | attached FX/weapon may be what is cut |
| 루멘 (각성) | hero-priest-awk-v9.webp | 힐(6) | 1 | e 잘림(몸) | figure (body+attached FX) touches edge T | margin | 🟡 | attached FX/weapon may be what is cut |
| 루멘 | hero-priest-v7.webp | 힐(6) | 1 | e 잘림(몸) | figure (body+attached FX) touches edge T | margin | 🟡 | attached FX/weapon may be what is cut |
| 올드윈 | hero-sage-v7.webp | 공격(2) | 2 | e 잘림(몸) | figure (body+attached FX) touches edge R | margin | 🟡 | attached FX/weapon may be what is cut |
| 타미 (각성) | hero-tamer-awk-v10.webp | 공격(2) | 2 | e 잘림(몸) | figure (body+attached FX) touches edge R | margin | 🟡 | attached FX/weapon may be what is cut |
| 에이라 (각성) | hero-valkyrie-awk-v10.webp | 공격(2) | 2 | e 잘림(몸) | figure (body+attached FX) touches edge R | margin | 🟡 | attached FX/weapon may be what is cut |
| 에이라 | hero-valkyrie-v7.webp | 공격(2) | 2 | e 잘림(몸) | figure (body+attached FX) touches edge R | margin | 🟡 | attached FX/weapon may be what is cut |
| 칼시 | hero-bone-v7.webp | 공격(2) | 2 | e 잘림(이펙트) | FX touches edge R | margin | 🟡 |  |
| 보르간 (각성) | hero-dwarf-awk-v9.webp | 승리(4) | 1 | e 잘림(이펙트) | FX touches edge T | margin | 🟡 |  |
| 한수 (각성) | hero-mathboy-awk-v9.webp | 공격(2) | 0 | e 잘림(이펙트) | FX touches edge B | margin | 🟡 |  |
| 바루 | hero-monk-v7.webp | 승리(4) | 1 | e 잘림(이펙트) | FX touches edge T | margin | 🟡 |  |
| 발도르 (각성) | hero-paladin-awk-v9.webp | 승리(4) | 1 | e 잘림(이펙트) | FX touches edge T | margin | 🟡 |  |
| 발도르 | hero-paladin-v11.webp | 승리(4) | 1 | e 잘림(이펙트) | FX touches edge T | margin | 🟡 |  |
| 루멘 (각성) | hero-priest-awk-v9.webp | 승리(4) | 1 | e 잘림(이펙트) | FX touches edge T | margin | 🟡 |  |
| 루멘 (각성) | hero-priest-awk-v9.webp | 힐(6) | 0 | e 잘림(이펙트) | FX touches edge T | margin | 🟡 |  |
| 루멘 | hero-priest-v7.webp | 승리(4) | 1 | e 잘림(이펙트) | FX touches edge T | margin | 🟡 |  |
| 루멘 | hero-priest-v7.webp | 힐(6) | 0 | e 잘림(이펙트) | FX touches edge T | margin | 🟡 |  |
| 아바쿠 | hero-abacus-idle8-v7.webp | 숨쉬기(idle8)(0) | 0 | e 숨쉬기 흔들림 | legs x range 3.8px | ≤3px | 🟡 |  |
| 파셀 | hero-alchemist-idle8-v7.webp | 숨쉬기(idle8)(0) | 0 | e 숨쉬기 흔들림 | legs x range 3.7px | ≤3px | 🟡 |  |
| 폴라 (각성) | hero-astro-awk-idle8-v9.webp | 숨쉬기(idle8)(0) | 0 | e 숨쉬기 흔들림 | legs x range 5.5px | ≤3px | 🟡 |  |
| 로안 (각성) | hero-blond-idle8-v7.webp | 숨쉬기(idle8)(0) | 0 | e 숨쉬기 흔들림 | legs x range 5.2px | ≤3px | 🟡 |  |
| 칼시 (각성) | hero-bone-awk-idle8-v9.webp | 숨쉬기(idle8)(0) | 0 | e 숨쉬기 흔들림 | legs x range 4.2px | ≤3px | 🟡 |  |
| 녹스 (각성) | hero-dknight-awk-idle8-v9.webp | 숨쉬기(idle8)(0) | 0 | e 숨쉬기 흔들림 | legs x range 4.1px | ≤3px | 🟡 |  |
| 녹스 | hero-dknight-idle8-v8c.webp | 숨쉬기(idle8)(0) | 0 | e 숨쉬기 흔들림 | legs x range 4.5px | ≤3px | 🟡 |  |
| 보르간 (각성) | hero-dwarf-awk-idle8-v9.webp | 숨쉬기(idle8)(0) | 0 | e 숨쉬기 흔들림 | legs x range 4.7px | ≤3px | 🟡 |  |
| 글라세 (각성) | hero-frost-awk-idle8-v9.webp | 숨쉬기(idle8)(0) | 0 | e 숨쉬기 흔들림 | legs x range 3.9px | ≤3px | 🟡 |  |
| 하스타 | hero-lancer-idle8-v7.webp | 숨쉬기(idle8)(0) | 0 | e 숨쉬기 흔들림 | legs x range 4.8px | ≤3px | 🟡 |  |
| 공식 | hero-math-idle8-v7.webp | 숨쉬기(idle8)(0) | 0 | e 숨쉬기 흔들림 | legs x range 3.9px | ≤3px | 🟡 |  |
| 미지 | hero-mathgirl-idle8-v7.webp | 숨쉬기(idle8)(0) | 0 | e 숨쉬기 흔들림 | legs x range 4.4px | ≤3px | 🟡 |  |
| 시엔 (각성) | hero-ninja-awk-idle8-v9.webp | 숨쉬기(idle8)(0) | 0 | e 숨쉬기 흔들림 | legs x range 3.1px | ≤3px | 🟡 |  |
| 바르코 (각성) | hero-pirate-awk-idle8-v9.webp | 숨쉬기(idle8)(0) | 0 | e 숨쉬기 흔들림 | legs x range 3.9px | ≤3px | 🟡 |  |
| 케라운 (각성) | hero-spellblade-awk-idle8-v9.webp | 숨쉬기(idle8)(0) | 0 | e 숨쉬기 흔들림 | legs x range 3.7px | ≤3px | 🟡 |  |
| 케라운 | hero-spellblade-idle8-v7.webp | 숨쉬기(idle8)(0) | 0 | e 숨쉬기 흔들림 | legs x range 4.1px | ≤3px | 🟡 |  |
| 로안 | hero-sword-idle8-v7.webp | 숨쉬기(idle8)(0) | 0 | e 숨쉬기 흔들림 | legs x range 5.4px | ≤3px | 🟡 |  |
| 에이라 (각성) | hero-valkyrie-awk-idle8-v9.webp | 숨쉬기(idle8)(0) | 0 | e 숨쉬기 흔들림 | legs x range 4.2px | ≤3px | 🟡 |  |
| 이그니 (각성) | hero-dragoon-awk-idle8-v9.webp | 숨쉬기(idle8)(0) | 7 | e 반복 끊김 | last→first change 15% vs median step 6% | similar | 🟡 |  |
| 보르간 (각성) | hero-dwarf-awk-idle8-v9.webp | 숨쉬기(idle8)(0) | 7 | e 반복 끊김 | last→first change 13% vs median step 4% | similar | 🟡 |  |
| 콤파 (각성) | hero-geometry-awk-idle8-v9.webp | 숨쉬기(idle8)(0) | 7 | e 반복 끊김 | last→first change 24% vs median step 10% | similar | 🟡 |  |
| 핑 (각성) | hero-hacker-awk-idle8-v9.webp | 숨쉬기(idle8)(0) | 7 | e 반복 끊김 | last→first change 14% vs median step 2% | similar | 🟡 |  |
| 하스타 (각성) | hero-lancer-awk-idle8-v9.webp | 숨쉬기(idle8)(0) | 7 | e 반복 끊김 | last→first change 11% vs median step 5% | similar | 🟡 |  |
| 볼트 (각성) | hero-mechanic-awk-idle8-v9.webp | 숨쉬기(idle8)(0) | 7 | e 반복 끊김 | last→first change 11% vs median step 4% | similar | 🟡 |  |
| 마진 (각성) | hero-merchant-awk-idle8-v9.webp | 숨쉬기(idle8)(0) | 7 | e 반복 끊김 | last→first change 16% vs median step 6% | similar | 🟡 |  |
| 타미 (각성) | hero-tamer-awk-idle8-v9.webp | 숨쉬기(idle8)(0) | 7 | e 반복 끊김 | last→first change 29% vs median step 7% | similar | 🟡 |  |
| 에이라 (각성) | hero-valkyrie-awk-idle8-v9.webp | 숨쉬기(idle8)(0) | 7 | e 반복 끊김 | last→first change 14% vs median step 6% | similar | 🟡 |  |

## 3. ⚪ 의도된 차이 (동작별 개수)

| 종류 | 동작 | 건수 |
|---|---|---|
| a 키 | 쓰러짐 | 118 |
| a 키 | 맞음 | 31 |
| a 키 | 헉헉 | 69 |
| a 키 | 포털 | 61 |
| a 키 | 앉기 | 122 |
| b 발끝 | 헉헉 | 8 |
| b 줄 안 발끝 | 공격 | 1 |
| e 같은 칸 | 서기 | 198 |
| e 방향 | 힐 | 2 |
| e 방향 | 힐받기 | 5 |
| e 방향 | 숨쉬기(idle8) | 2 |
| e 방향 | 헉헉 | 1 |
| e 방향 | 앉기 | 2 |
| e 방향 | 생각 | 1 |
| e 방향 | 승리 | 1 |

- 키 차이 ⚪ = 맞음 · 쓰러짐 · 포털 · 앉기 · 헉헉 (자세 자체가 낮음). 단 **포털 0~1칸(앞모습)이 서기보다 10~15% 작게 그려진 시트가 여럿**(예: 엘프 각성 104/120) — 뒷모습 연출이라 ⚪ 로 둠.
- 방향 ⚪ 14건 = 실루엣 비교로 「뒤집힘」 의심이 떴으나 눈으로 확인하니 모두 오른쪽을 봄(무기를 내려놓거나 이펙트가 붙어 모양이 바뀐 것) — `png/facing-check-valkyrie-ninja-tamer.png`.

## 4. 먼저 고칠 10가지

| # | 용사 | 동작 | 무엇이 문제 | 고치는 길 | 그림 |
|---|---|---|---|---|---|
| 1 | 조련사 각성 (타미) | 숨쉬기 띠 | 8칸 중 0~1칸 키 117~119 → 2~7칸 131~133(+13%) · 다리 가운데 10.6px 옆으로 · 끝→처음 바뀜 29% → 숨 쉴 때마다 갑자기 커졌다 작아짐 | 그림 다시(숨쉬기 8칸) | png/hero-tamer-awk-idle8-v9.png |
| 2 | 녹스 기본 · 각성 | 숨쉬기 띠 ↔ 시트 | 숨쉬기 띠는 대검을 앞에 꽂은 다른 자세 · 키 117~123 vs 시트 109(+7~13%) · 가로 +14~15px → 서기 ↔ 걷기/공격 바뀔 때 몸이 튐 · 시트 서기도 칸 가운데에서 왼쪽 12~19px | 코드(가로 위치 맞춤) + 선택: 띠 다시 | png/hero-dknight-idle8-v8c.png · png/hero-dknight-v8.png |
| 3 | 엘프 각성 | 힐받기 · 생각 | 서 있는 모습 그대로 통째로 줄여 그림: 키 93~97 / 120 (−19~22%) — 「작아짐」이 바로 보임 | 그림 다시(4칸) 또는 코드 확대(약 1.25배) | png/hero-elf-awk-v9.png |
| 4 | 해적 각성 | 생각 | 키 92~96 / 120 (−20~23%) | 그림 다시(2칸) | png/hero-pirate-awk-v9.png |
| 5 | 드론(호버) 기본 | 힐 | 키 91 / 118 (−23%) · 각성은 힐받기 −19% · 생각 −18% | 그림 다시 | png/hero-drone-v11.png |
| 6 | 상인 각성 · 음유시인 각성 · 성기사 각성 · 수학소녀 기본/각성 · 칸델 기본 | 힐받기 · 생각 | 키 −16~−19% (같은 「통째로 줄임」) | 그림 다시(용사마다 4칸) | png/hero-merchant-awk-v9.png · png/hero-mathgirl-v7.png |
| 7 | 석궁(아르발) 각성 | 숨쉬기 띠 | 깃털이 칸 위에 잘림(3~6칸) · 키 128→136 출렁 | 그림 다시 또는 띠를 아래로 몇 px + 칸 위 여백 | png/hero-crossbow-awk-idle8-v9.png |
| 8 | 프로스트(글라세) · 해적 기본 | 숨쉬기 띠 | 다리 가운데가 8칸 동안 6.4~6.7px 좌우로 흔들림(서 있는데 미끄러짐) | 코드(칸마다 가로 보정 표) 또는 그림 다시 | png/hero-frost-idle8-v7.png · png/hero-pirate-idle8-v7.png |
| 9 | 각성 시트 29장 전체 | 모든 줄 | 색 수 중앙 14만 색(기본 시트 중앙 967) · 같은 용사 기본 ↔ 각성 질감 차이 · 사양 64색과 거리 큼 | 코드/도구(팔레트 줄이기 일괄 처리 · 그림 다시 아님) | — |
| 10 | 마녀 · 닌자 · 석궁 · 글라세 · 해골 각성 | 서기 키 | 각성 서기 키 129~132 vs 기본 118 (+9~12%) · 각성하면 캐릭터가 커 보임 | 판단 필요(날개 · 모자라 의도일 수 있음) · 줄이려면 코드 배율 | png/hero-witch-awk-v9.png |

## 5. 참고 (정확도 낮은 지표)

- c 머리폭 266건(🟡): 몸 위 22% 가장 넓은 줄 = 모자 · 머리카락 · 무기 · 이펙트가 섞여 머리 크기를 못 가려냄 → 참고만 (힐 80, 숨쉬기(idle8) 64, 힐받기 63, 생각 33, 걷기 23, 서기 3).
- e 같은 칸 198건 = 전부 서기(0줄) 2~4칸이 1칸 복사(의도 · 숨쉬기 띠를 못 받을 때만 보임).
- e 색 수 118건 = 256색 넘는 시트(0절 참고).
- 색 바뀜(c 색)은 공격 · 힐 이펙트 색과 몸 색을 가려내지 못함 → 공격/힐에서만 4건 · 머리 · 갑옷 색이 바뀐 칸은 기계로 찾지 못함(눈으로 본 엘프 · 녹스 · 발키리 · 닌자 · 조련사 시트에서는 같은 캐릭터 색).
- 발키리 기본 힐받기: 창을 내려놓아 무기가 사라짐(눈 확인) — 의도인지 선생님 판단.

## 6. 못 잰 것

- 무기가 칸마다 생겼다 사라짐(닌자 · 마검사 같은 것)은 기계로 못 잡음 — 11/24 점검 뒤 v11 로 다시 그려진 상태이고 이번엔 눈으로 일부만 봄.
- 실제 화면 크기(폰 · TV)에서 얼마나 눈에 띄는지 — 브라우저로 띄워 보지 않음. 위 🔴 는 「학생이 볼 수 있는 줄 · 크기」 기준 추정.
- 머리 크기 · 얼굴 모양 변화 · 캐릭터가 다른 사람처럼 보이는지 — 지표가 거침(5절).
