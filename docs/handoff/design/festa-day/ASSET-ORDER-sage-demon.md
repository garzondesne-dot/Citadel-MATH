# 🎨 작업대 주문서 — 「사실 현자가 마왕이었다」 (축제의 날)

🌊 설계 2 방 · 2026-12-03 KST · 설계 = `FINALE-v1.md` 10절(10-1 태초의 주문 · 10-10 현자가 없다 · 10-11 묘하게 닮은 현자)

## 0. 한눈에

| # | 그림 | 칸 | 프레임 | 쓰는 곳 | 급함 |
|---|---|---|---|---|---|
| A | **현자 마왕**(선생님을 묘하게 닮음) | 보스 192×192 | 12 | 20 ~ 35분 결전 · TV 크게 | ⭐ 1순위 |
| B | **탈이 벗겨진 현자**(선생님을 닮은 웃는 얼굴) | 보스 192×192 | 4 | 합동 일격 뒤 · 선생님 입장과 겹침 | ⭐ 1순위 |
| C | 거꾸로 도는 시계(판 + 바늘 따로) | 64×64 · 바늘 64×64 | 각 1 | 태초의 주문 · 바늘은 코드로 돌림 | 2순위 |
| D | 금 간 힌트 단추(💡 현자의 빛이 꺼진 모습) | 32×32 | 1 | 현자가 없다 · 학생 폰 | 3순위(없으면 지금 단추 + 금 효과 코드) |

- 새로 안 그리는 것(재사용): 평소 현자 = `hero-sage-v2c.webp`(7번) · 사슬 = st-bind · hst-bind · 결계 벽 · 깨짐 = 코드 · 상태이상 7종 = st- · hst- · rage- · 빛 구슬 = 차원문.
- **⚠ 비공개 그림**: A · B 는 선생님 얼굴을 닮음 → 결과 그림과 참고 사진 모두 **저장소 · 공개 팩 · 체험판 · 학교판에 넣지 않음**. 받은 그림은 선생님 반 수업 때만 비공개 저장소에서 불러옴(손발 #1 이 자리 정함). C · D 는 일반 그림(저장소 규칙대로).

## 1. 선생님이 준비할 것

1. **얼굴 사진 1 ~ 2장**: 정면 · 어깨 위 · 밝은 곳 · 안경을 쓰시면 쓴 채로. 작업대 방에 **직접 올려 주세요**(이 주문서 · 저장소에는 사진을 두지 않음).
2. **닮게 할 특징 3 ~ 4개** — 아래 칸에 적어 주시면 프롬프트 [특징] 자리에 넣습니다. 사진만 주셔도 작업대 방이 골라 씁니다.

| 특징 | 선생님 답(예시) |
|---|---|
| 안경 | 예: 검은 뿔테 · 둥근 · 없음 |
| 머리 모양 · 색 | 예: 짧은 검은 머리 · 옆 가르마 |
| 얼굴 특징 | 예: 수염 · 눈썹 진함 · 웃을 때 눈이 휘어짐 |
| 자주 입는 옷 색 | 예: 남색 니트 · 회색 재킷 |

- 원칙: **사진을 그대로 옮기지 않고 특징만** 픽셀로 → 「어? 누구 닮았는데…」 수준. 마왕(A)은 **묘하게**(특징 2 ~ 3개 · 그림자 속), 웃는 현자(B)는 **확실히**(특징 모두 · 밝게).

## 2. 프롬프트 (그림 AI 에 그대로 · 맨 앞에 `docs/ASSET-SPEC.md` 6-0 STYLE BIBLE)

### A. 현자 마왕 (보스 192×192 · 12 프레임)

첨부: ① `hero-sage-v2c.webp`(평소 현자 · 옷 · 지팡이 · 수염 기준) ② 선생님 사진

```
[STYLE BIBLE above]
Use attached image 1 as the exact character reference: the kind old sage "Oldwin" (robe, staff, colors).
Use attached image 2 ONLY as a likeness hint for the face: subtly carry over these features in pixel-art form,
not photorealistic, no direct copy of the photo: [특징 2~3개, 예: black horn-rimmed glasses, short black side-parted hair].
Now draw him as a DEMON-KING version of himself: the same sage, but corrupted — tall dark hooded robe turned black
and crimson, his staff now crowned with a glowing CLOCK whose hands spin backwards, cracked hourglass motifs,
glowing red eyes behind the glasses, a huge long shadow spreading behind him. Calm, smiling, frightening.
The viewer should feel "wait... he looks familiar" — keep the likeness subtle, partly in shadow.
Sprite sheet of ONE BOSS, 3/4 view, facing LEFT. Native cell 192x192 px, same ground baseline.
Rows: idle 4 frames (breathing, clock-staff glow pulse), attack 4 frames (raises clock-staff, clock hands
spin backwards, time-wave burst, recover), hit 1 frame, defeated 3 frames (stagger, kneel, the dark hood and
mask cracking with light leaking out). Same size, colors and proportions in every frame.
Magenta #FF00FF background, upscaled 8x nearest-neighbor.
```

### B. 탈이 벗겨진 현자 (보스 192×192 · 4 프레임)

첨부: ① A 결과 ② `hero-sage-v2c.webp` ③ 선생님 사진

```
[STYLE BIBLE above]
Same character and same scale as attached image 1 (the demon-king sage), at the moment his dark mask and hood
fall away and he becomes the kind old sage again (robe colors of attached image 2).
His face now clearly resembles attached image 3 in pixel-art form: [특징 모두, 예: black horn-rimmed glasses,
short black side-parted hair, eyes that curve when smiling, navy sweater collar under the robe].
Warm, proud, gentle smile. Soft golden light from above. 3/4 view, facing LEFT.
Native cell 192x192 px, same ground baseline as image 1. One row, 4 frames:
(1) black mask and hood breaking into pieces of dark glass falling away,
(2) kneeling, looking up, surprised then smiling,
(3) standing up, smiling warmly, one hand on his chest,
(4) smiling with eyes closed, one hand raised as if to say "well done".
Magenta #FF00FF background, upscaled 8x nearest-neighbor.
```

### C. 거꾸로 도는 시계 (판 1 + 바늘 1)

```
[STYLE BIBLE above]
Two separate pixel-art props on magenta #FF00FF, same style as a dark magical dungeon item:
(1) an ornate antique clock face, round, dark bronze frame with crimson glowing runes instead of numbers,
center hole visible, NO hands. Native 64x64 px.
(2) the clock HANDS only (one long, one short, joined at the center pivot, pointing straight up), crimson glow.
Native 64x64 px, the pivot exactly at the center pixel (32,32).
No text, no numbers. Upscaled 8x nearest-neighbor.
```

### D. 금 간 힌트 단추 (32×32 · 선택)

```
[STYLE BIBLE above]
A small round magic hint button: a glowing lightbulb-shaped light orb in a stone socket, but its light is OUT —
grey, cracked across, a thin wisp of smoke. Native 32x32 px. Magenta #FF00FF background, upscaled 8x.
```

## 3. 받은 뒤 (작업대 방 → 손발 #1)

1. 격자 · 팔레트 맞춤 · 마젠타 지우기 · 프레임 자르기 · 발 기준선(A · B 같은 기준선 — B 가 A 자리에서 바로 바뀌어야 함).
2. **선생님 컨펌**: A 가 「묘하게」인지(너무 닮으면 그림자 더 · 안 닮으면 특징 하나 더) · B 가 「확실히」인지.
3. A · B = 비공개 자리(손발 #1) · C · D = `assets/art/` 일반 등록.
4. 이름 제안: `boss-sage-demon` · `boss-sage-unmask` · `fx-clock-face` · `fx-clock-hand` · `ui-hint-broken`.

## 4. 대체안 (사진 · 그림이 늦으면)

- A 없음 → 평소 현자(`hero-sage-v2c`)를 2배 크기 + 어둡게 + rage-aura 겹침 + 붉은 눈 점(코드).
- B 없음 → 평소 현자 승리 동작.
- C 없음 → 이모지 🕰 + 코드 회전.
