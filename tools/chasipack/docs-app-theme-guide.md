# 모두의 던전 앱 고치기: 「던전 배경 rd-dNN 이 도감에 없어요」 경고 없애기

대상은 모두의 던전 앱 v1.1 정식 b254 입니다. 차시 팩 올리기 화면에서 `theme: "rd-d01"` ~ `"rd-d12"` 를 넣으면 ✘ 가 뜨고 저장이 막힙니다.

## 1. 원인 (b254 빌드에서 확인)

| 곳 | 하는 일 | rd-d01~12 |
|---|---|---|
| 화면 배경 표 (index 번들의 `Ix`) | `{...themes.dungeons, rd-d01 → art/rdun/bg-d01-v1h.webp … rd-d12}` | ✅ 있음 (그림도 `art/rdun/bg-dNN-v1h.webp` 12장 다 있음) |
| 팩 올리기 검사 (TeacherApp 번들의 `theme:` 검사) | `theme: id => !id \|\| id in 과목팩.themes.dungeons` | ❌ 없음 |

`themes.dungeons` 에는 옛 배경 12개만 있습니다: 01-burrow · 02-deep-forest · 04-mine · 05-ruins · 06-frost · 07-volcano · 11-keyvault · 12-skygarden · 14-chainmine · 15-ridge · 16-twinworks · 17-mirror.

새 던전 12종의 배경은 화면 표에만 코드로 덧붙어 있고, 검사 표에는 들어가 있지 않습니다. 그래서 그림은 그릴 수 있는데도 팩 검사에서 「도감에 없다」가 뜹니다.

## 2. 고치는 법 (둘 중 하나)

### A안 (추천): 검사가 화면과 같은 표를 보게 하기. 한 줄이면 됩니다.

1. 소스에서 `rdun/bg-` 를 찾습니다. `rd-d${..}` → `art/rdun/bg-${..}-v1h.webp` 를 만드는 배경 표가 나옵니다(번들 이름 `Ix`, `Gv(theme)` 가 이 표를 씁니다). 이 표를 `export` 합니다. 예: `export const DUNGEON_BG = {...}`.
2. 소스에서 `이 도감에 없어요` 를 찾습니다. 차시 팩 올리기 화면(TeacherApp)이 넘기는 검사 묶음 `{ sheet, theme, attack, builtIn }` 이 나옵니다.
3. `theme` 줄을 다음처럼 바꿉니다.
   ```ts
   // 전
   theme: id => !id || id in subject.themes.dungeons,
   // 후
   theme: id => !id || id in DUNGEON_BG,
   ```
4. 장점: 앞으로 배경을 화면 표에 더하기만 하면 검사도 함께 통과합니다.

### B안: 과목 데이터에 rd 배경 12개를 등록하기

1. `subjects/common-math2/` 와 `subjects/school/` 의 테마 데이터(`themes.dungeons`)에 아래 12줄을 더합니다.
   ```ts
   "rd-d01": "art/rdun/bg-d01-v1h.webp",
   "rd-d02": "art/rdun/bg-d02-v1h.webp",
   // … d03 ~ d11 같은 꼴
   "rd-d12": "art/rdun/bg-d12-v1h.webp",
   ```
2. 배경 표(`Ix`)에 따로 붙어 있는 `Array.from({length:12} … rd-d…)` 덩어리는 지웁니다. 같은 것이 두 번 있지 않게 하기 위해서입니다.

## 3. 고친 뒤 확인

1. 빌드 번호를 올려 배포합니다(b255 등).
2. 팩 올리기에서 `theme: "rd-d10"` 팩을 엽니다. 검사용 원본은 `/mnt/project-files/차시팩/만든 것/2026-12-11-m1-1-01/m1-1-01.json` 입니다.
3. 이 두 가지를 확인합니다.
   - ✘ 배경(theme) 줄이 없어야 합니다.
   - 미리 보기 배경이 💀 그림자 성(보라 · 붉은 커튼 홀)이어야 합니다.
4. 성채 · 내장 차시처럼 옛 배경을 쓰는 팩이 그대로 열리는지도 봅니다.

## 4. 차시팩 프로그램 쪽 (이미 반영함)

- 앱이 고쳐지기 전까지는 프로그램이 rd 배경을 닮은 옛 배경으로 바꿔 넣습니다. 예: d10 → 11-keyvault. 그래서 지금 만드는 팩은 경고 없이 저장됩니다.
- 앱을 고친 뒤 알려 주세요. `tools/chasipack/chasipack/apppack.py` 의 `APP_RD_THEMES = True` 한 줄만 바꾸면, 팩에 던전 원래 배경(rd-dNN)이 들어갑니다.
- 「서술 칸 없음」 ⚠ 도 고쳤습니다. 소레이드 단계마다 나의 풀이(say) 한 줄이 들어갑니다. 근거 줄(why)은 원고에 근거 문장이 없어서 비워 두었습니다. why 는 꼭 있어야 하는 칸이 아닙니다.

## 5. 학교급 · 학년 구분 (12-12 덧붙임)

- 지금 앱(b254)은 팩을 올릴 때 `id · no · title · unit · theme · pct · goal · std · sheet · next` 만 남깁니다. 나머지 칸은 버립니다. 그래서 학교급 · 학년 · 권을 구분할 칸이 없습니다.
- `no` 는 권마다 01부터 다시 셉니다. 그래서 M1-1-01 과 C1-1-01 이 둘 다 「1차시」가 됩니다.
- 팩 쪽(반영함):
  - `book: "M1"`, `school: "중"`, `grade: 1`, `subject: "수학1"` 칸을 넣습니다.
  - `unit` 앞에 「M1 중1 수학1 · 」을 붙여, 지금 앱 화면에서도 구분되게 했습니다.
- 앱 쪽에서 할 일:
  1. 팩 읽기(소스에서 `source:{file:"upload"` 근처)의 반환 객체에 `...t.book?{book:String(t.book)}:{}` 같은 꼴로 `book · school · grade · subject` 를 남깁니다.
  2. 차시 목록을 `school → grade → book → no` 순서로 묶고 정렬합니다.
  3. 같은 `no` 가 다른 권에 있어도 겹치지 않게, 구분 열쇠를 `id`(예: m1-1-01)로 씁니다.
