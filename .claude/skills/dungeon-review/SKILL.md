---
name: dungeon-review
description: 모두의 던전 프로젝트 방 「📦 검수 꾸러미」(교과서 · 차시팩 생성기 · 웹페이지 · 배포 앱)를 검수해 검수판에 빈틈을 올리고, 선생님 👍/👎 판정을 패턴 장부로 배워 다음 검수에 적용할 때 사용. 「검수 꾸러미」 「검수해」 「검수판」 「패턴 학습」이 나오면 쓴다.
---

# 모두의 던전 검수 (머리 방)

원본: `docs/review/README.md`(흐름) · `docs/review/CHECKLIST.md`(기준) · `docs/review/PATTERNS.md`(선생님에게서 배운 것 · 기준보다 우선).
검수판 = https://claude.ai/artifact/N3ro3T8dfJFEoeeyaTiHEn (db: `issues` · `packages`).

## A. 꾸러미가 오면
1. `packages/<번호>` 에 {no, title, product, at(KST), stage} 쓰기.
2. 읽기: PATTERNS.md 전체 → CHECKLIST 의 공통 C + 그 산출물 절 (+ 공통수학2 차시면 ⚖ B 절 · 우리 팩 = `lessons/` · 베타 `docs/handoff/design5/packs-server/` · `docs/CLASS-LOG.md`).
3. 큰 꾸러미 = Agent 를 기준 절마다 하나씩 동시에(최대 5) · 각자에게 꾸러미 위치 · 그 절 · PATTERNS 전문을 주고 「빈틈 JSON 배열만」 받기. 결론을 미리 주지 않음.
4. 빈틈 하나 = `issues/<꾸러미>-<번호>`:
   {pkg, product(T/G/W/A/C), sev(red/org/yel/ask), where, what, rule(체크 번호 · P 번호), fix, cmp(good/miss/bad · B절만), status:"open", by:"auto", conf(0~1)}
   - PATTERNS 에 「안 잡음」 줄과 같은 꼴이면 올리지 않음 · 「등급 바꿈」 줄이 있으면 그 등급.
   - 확신 낮음(conf < 0.6)은 sev 를 한 칸 낮추지 말고 what 앞에 「확인 필요」.
5. 단계(PATTERNS 표)에 맞춰 선생님께 보일 줄을 고름: ① 전부 ② 🔴 · ❓ + 무작위 5 (`sample:true`) ③ 🔴 · ❓.
6. 돌려주기 = 프로젝트 방에 「🔍 검수 결과 #n · 🔴 a · 🟠 b · 🟡 c · ❓ d · 검수판 주소」 · 선생님께 한 줄 + 볼 것.

## B. 선생님 판정 배우기 (꾸러미 판정이 끝나면 · 또는 「배워」)
1. `issues` 에서 그 꾸러미 줄을 모두 읽기: `verdict`(ok/no) · 바뀐 `sev` · `note` · 선생님이 더한 줄(`by` 없음).
2. 같은 꼴끼리 묶어 PATTERNS 「배운 패턴」에 줄 추가(줄 쓰는 법 그대로) · 한 줄짜리 우연은 「후보」로만.
3. 일치율 = 👍 / (👍 + 👎) 를 산출물별로 세어 PATTERNS 단계 표 아래 「지금 단계」에 적기.
4. 커밋 「🧠 검수 패턴 +n (꾸러미 #)」 · 선생님께 「배운 것 n줄 · 지금 단계」 한 줄.

## 지킬 것
- 꾸러미 코드 · 문서를 고치지 않음. 학생 정보 · 비밀 값 · 미래교육상 문장을 검수판에 적지 않음.
- ❓ 는 모아서 고르기 창(4개씩 · 추천 맨 앞).
- 선생님 판정이 CHECKLIST 와 부딪히면 PATTERNS 를 따르되 CHECKLIST 를 고칠지 선생님께 한 줄로 여쭘.
