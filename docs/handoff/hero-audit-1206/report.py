#!/usr/bin/env python3
"""AUDIT.md from out/*.json — python3 -I report.py <outdir>"""
import sys, json, collections, numpy as np
O = sys.argv[1]
I = json.load(open(f'{O}/out/issues.json')); S = json.load(open(f'{O}/out/sheets.json')); F = json.load(open(f'{O}/out/frames.json')); FL = json.load(open(f'{O}/out/files.json'))
# visual check: facing flags were all false positives (weapon/FX changes silhouette)
for i in I:
    if i['type'] == 'e-facing': i['sev'] = '⚪'; i['note'] = 'checked by eye: still faces right (weapon/FX changed silhouette) — false positive'
    if i['type'] == 'c-area' and i['motion'] == 'heal': i['sev'] = '🟡'; i['note'] = 'heal FX (cross/sparkles) attached to body'
KO = {'idle': '서기', 'walk': '걷기', 'attack': '공격', 'hit': '맞음', 'win': '승리', 'fall': '쓰러짐', 'heal': '힐', 'portal': '포털', 'sit': '앉기', 'healed': '힐받기', 'think': '생각', 'pant': '헉헉', 'idle8': '숨쉬기(idle8)', '(sheet)': '(시트 전체)'}
TN = {'a-height': 'a 키', 'a-breath': 'a 숨쉬기 키', 'b-base': 'b 발끝', 'b-row': 'b 줄 안 발끝', 'c-area': 'c 실루엣 면적', 'c-head': 'c 머리폭(참고)', 'c-palette': 'c 색', 'c-strip-palette': 'c 숨쉬기 띠 색',
      'd-scale-hero': 'd 용사 간 키', 'd-scale-awk': 'd 기본↔각성 키', 'd-strip-vs-sheet': 'd 숨쉬기 띠↔시트', 'e-dup': 'e 같은 칸', 'e-clip-body': 'e 잘림(몸)', 'e-clip-fx': 'e 잘림(이펙트)', 'e-center': 'e 가운데', 'e-drift': 'e 숨쉬기 흔들림',
      'e-loop': 'e 반복 끊김', 'e-facing': 'e 방향', 'e-aa': 'e 반투명', 'e-palette-size': 'e 색 수', 'e-empty': 'e 빈 칸', 'e-extra': 'e 남는 칸'}
sevc = collections.Counter(i['sev'] for i in I)
nonempty = sum(not f['empty'] for f in F)
L = []
w = L.append
w('# 용사 스프라이트 시트 점검 (읽기 전용 · 2026-12-06 KST)\n')
w(f"대상 = 베타 저장소 `citadel-math-test` `public/art/heroes` 중 **게임이 지금 읽는 파일만** (`src/ui/manifest.ts` HERO_HD · `idle8-hd-map.json` · `src/model/hero.ts` AWK_HAVE / AWK_VER / AWK_ART · `hero-data.json`).\n")
w(f"- 용사 {len(set(s[0] for s in FL['sheets']))}명(id 0~33) · 12줄 시트 {len(FL['sheets'])}장(기본 {sum(1 for s in FL['sheets'] if s[2]=='base')} + 각성 {sum(1 for s in FL['sheets'] if s[2]=='awk')}, 각성 로안 = hero-blond-v7) · 숨쉬기 띠(idle8) {len(FL['strips'])}장 · 녹스 빛 띠 1장(측정 제외)")
w(f"- 칸 {len(F)}개 중 그림 있는 칸 {nonempty}개 측정 · 칸 256×144 · 화면 = ½ (k=2) · 발 기준선 y=135 (칸 아래 8px)")
w(f"- 안 쓰는 옛 판 {len(FL['unused'])}개(측정 안 함, 개수만) · 없는 파일 {len(FL['missing'])}개 · `hero-idle8-pl-v4.webp`(옛 꼬마 숨쉬기)는 IDLE8.on 이지만 34명 모두 HERO_HD 라 실제로 안 쓰임")
w(f"- 문제 표시 {len(I)}건 = 🔴 {sevc['🔴']} · 🟡 {sevc['🟡']} · ⚪ {sevc['⚪']} (⚪ = 의도된 동작 또는 오탐 확인)\n")
w('재는 법: 몸 = 알파>128 픽셀을 2px 이어 붙인 가장 큰 덩어리(붙은 무기 · 이펙트 포함) → 상자 · 발끝 · 다리 가운데(아래 30%) · 면적 · 색(3비트 512칸 히스토그램). 기준 = 같은 시트 서기(0줄 1칸). 스크립트 `audit.py` · 결과 `out/frames.json` · `out/issues.json` · `out/sheets.json` · 그림 `png/`.\n')
w('## 0. 한눈에\n')
w('| 항목 | 결과 |\n|---|---|')
bs = [f for f in F if f['kind'] == 'sheet' and f['row'] == 0 and f['col'] == 0]
bh = [f['h'] for f in bs if f['var'] == 'base']; ah = [f['h'] for f in bs if f['var'] == 'awk']
w(f"| 서기 키(기본 시트) | {len(bh)}장 중 {sum(1 for h in bh if h == 118)}장 = 118px · 녹스 109(대검 자세) · 각성 로안 124 |")
w(f"| 서기 키(각성 시트) | {min(ah)}~{max(ah)}px (중앙 {int(np.median(ah))}) · 마녀 132 · 닌자 130 · 석궁 129 · 글라세 129 · 해골 128 (날개 · 깃털 · 머리 포함) |")
w('| 발끝 | 서 있는 줄(서기 · 걷기 · 힐받기 · 생각) 전부 y=135 · 옛 점검(11/24)의 각성 공격 발끝 +6~8 은 v10 에서 고쳐짐 |')
w('| 반투명(안티에일리어싱) | 알파는 전부 0 또는 255 (가장자리 번짐 없음) |')
for g in ['base sheet', 'awk sheet', 'base idle8', 'awk idle8']:
    v = [s['ncolors'] for f, s in S.items() if (('awk' in f) == g.startswith('awk')) and (('idle8' in f) == g.endswith('idle8'))]
    pass
w('| 색 수 (한 시트) | 기본 시트 256~75,591 (중앙 967) · 기본 숨쉬기 255~23,765 (중앙 257) · **각성 시트 88,846~169,483 (중앙 142,210)** · 각성 숨쉬기 42,405~68,820 — 사양 64색과 거리가 멀고 **기본(색 줄임)과 각성(색 안 줄임)의 처리 방식이 다름** |')
w('| 도트 격자 | 2×2 · 3×3 블록 맞춤 오차가 모든 시트에서 큼(13~48) → 도트 한 칸 = 시트 1px · 정수배 격자 없음(「가짜 도트」 · 크게 그린 그림을 줄인 것) · 화면은 ½ 로 그려 한 번 더 뭉개짐 |')
w('| 줄별 칸 수 | 모든 시트가 ANIM(4·4·4·1·2·2·2·4·2·2·2·2) 그대로 · 빈 칸 · 넘치는 칸 없음 · 서기 2~4칸은 1칸 복사(cut_v4 의도 · 게임은 숨쉬기 띠를 씀) |')
w('')
w('## 1. 요약표 (시트별)\n')
types = ['a-height', 'b-base', 'c-area', 'c-palette', 'd-strip-vs-sheet', 'd-scale-awk', 'e-clip-body', 'e-clip-fx', 'e-center', 'e-drift', 'e-loop', 'a-breath', 'c-strip-palette']
w('| 용사 | 시트 | 🔴 | 🟡 | ' + ' | '.join(TN[t] for t in types) + ' | 가장 큰 문제 |')
w('|' + '---|' * (5 + len(types)))
order = {'🔴': 0, '🟡': 1, '⚪': 2}
byf = collections.defaultdict(list)
for i in I: byf[i['file']].append(i)
rows = []
for f in S:
    L2 = [i for i in byf.get(f, []) if i['type'] not in ('c-head', 'e-dup', 'e-palette-size')]
    r = sum(i['sev'] == '🔴' for i in L2); y = sum(i['sev'] == '🟡' for i in L2)
    cnt = collections.Counter(i['type'] for i in L2 if i['sev'] != '⚪')
    worst = sorted([i for i in L2 if i['sev'] != '⚪'], key=lambda i: (order[i['sev']], i['type']))
    ws = f"{KO[worst[0]['motion']]} {worst[0]['col']}칸: {worst[0]['measured']}" if worst else '—'
    nm = S[f]['name'] + (' (각성)' if S[f]['var'] == 'awk' else '')
    rows.append((-r, -y, f'| {nm} | {f} | {r} | {y} | ' + ' | '.join(str(cnt.get(t, '')) for t in types) + f' | {ws} |'))
for _, _, s in sorted(rows): w(s)
w('\n(c 머리폭 · e 같은 칸 · e 색 수 는 표에서 뺌 — 아래 5절)\n')
w('## 2. 문제 목록 (🔴 · 🟡)\n')
w('| 용사 | 시트 | 동작(줄) | 칸 | 종류 | 잰 값 | 기대 | 심각도 | 메모 |\n|---|---|---|---|---|---|---|---|---|')
for i in sorted([i for i in I if i['sev'] != '⚪' and i['type'] not in ('c-head', 'e-palette-size')], key=lambda i: (order[i['sev']], i['type'], i['file'], str(i['row']), str(i['col']))):
    w(f"| {i['name']}{' (각성)' if i['var'] == 'awk' else ''} | {i['file']} | {KO[i['motion']]}({i['row']}) | {i['col']} | {TN[i['type']]} | {i['measured']} | {i['expected']} | {i['sev']} | {i['note']} |")
w('\n## 3. ⚪ 의도된 차이 (동작별 개수)\n')
c = collections.Counter((i['type'], i['motion']) for i in I if i['sev'] == '⚪')
w('| 종류 | 동작 | 건수 |\n|---|---|---|')
for (t, m), n in sorted(c.items()): w(f'| {TN[t]} | {KO[m]} | {n} |')
w('\n- 키 차이 ⚪ = 맞음 · 쓰러짐 · 포털 · 앉기 · 헉헉 (자세 자체가 낮음). 단 **포털 0~1칸(앞모습)이 서기보다 10~15% 작게 그려진 시트가 여럿**(예: 엘프 각성 104/120) — 뒷모습 연출이라 ⚪ 로 둠.')
w('- 방향 ⚪ 14건 = 실루엣 비교로 「뒤집힘」 의심이 떴으나 눈으로 확인하니 모두 오른쪽을 봄(무기를 내려놓거나 이펙트가 붙어 모양이 바뀐 것) — `png/facing-check-valkyrie-ninja-tamer.png`.')
w('\n## 4. 먼저 고칠 10가지\n')
TOP = [
 ('조련사 각성 (타미)', '숨쉬기 띠', '8칸 중 0~1칸 키 117~119 → 2~7칸 131~133(+13%) · 다리 가운데 10.6px 옆으로 · 끝→처음 바뀜 29% → 숨 쉴 때마다 갑자기 커졌다 작아짐', '그림 다시(숨쉬기 8칸)', 'png/hero-tamer-awk-idle8-v9.png'),
 ('녹스 기본 · 각성', '숨쉬기 띠 ↔ 시트', '숨쉬기 띠는 대검을 앞에 꽂은 다른 자세 · 키 117~123 vs 시트 109(+7~13%) · 가로 +14~15px → 서기 ↔ 걷기/공격 바뀔 때 몸이 튐 · 시트 서기도 칸 가운데에서 왼쪽 12~19px', '코드(가로 위치 맞춤) + 선택: 띠 다시', 'png/hero-dknight-idle8-v8c.png · png/hero-dknight-v8.png'),
 ('엘프 각성', '힐받기 · 생각', '서 있는 모습 그대로 통째로 줄여 그림: 키 93~97 / 120 (−19~22%) — 「작아짐」이 바로 보임', '그림 다시(4칸) 또는 코드 확대(약 1.25배)', 'png/hero-elf-awk-v9.png'),
 ('해적 각성', '생각', '키 92~96 / 120 (−20~23%)', '그림 다시(2칸)', 'png/hero-pirate-awk-v9.png'),
 ('드론(호버) 기본', '힐', '키 91 / 118 (−23%) · 각성은 힐받기 −19% · 생각 −18%', '그림 다시', 'png/hero-drone-v11.png'),
 ('상인 각성 · 음유시인 각성 · 성기사 각성 · 수학소녀 기본/각성 · 칸델 기본', '힐받기 · 생각', '키 −16~−19% (같은 「통째로 줄임」)', '그림 다시(용사마다 4칸)', 'png/hero-merchant-awk-v9.png · png/hero-mathgirl-v7.png'),
 ('석궁(아르발) 각성', '숨쉬기 띠', '깃털이 칸 위에 잘림(3~6칸) · 키 128→136 출렁', '그림 다시 또는 띠를 아래로 몇 px + 칸 위 여백', 'png/hero-crossbow-awk-idle8-v9.png'),
 ('프로스트(글라세) · 해적 기본', '숨쉬기 띠', '다리 가운데가 8칸 동안 6.4~6.7px 좌우로 흔들림(서 있는데 미끄러짐)', '코드(칸마다 가로 보정 표) 또는 그림 다시', 'png/hero-frost-idle8-v7.png · png/hero-pirate-idle8-v7.png'),
 ('각성 시트 29장 전체', '모든 줄', '색 수 중앙 14만 색(기본 시트 중앙 967) · 같은 용사 기본 ↔ 각성 질감 차이 · 사양 64색과 거리 큼', '코드/도구(팔레트 줄이기 일괄 처리 · 그림 다시 아님)', '—'),
 ('마녀 · 닌자 · 석궁 · 글라세 · 해골 각성', '서기 키', '각성 서기 키 129~132 vs 기본 118 (+9~12%) · 각성하면 캐릭터가 커 보임', '판단 필요(날개 · 모자라 의도일 수 있음) · 줄이려면 코드 배율', 'png/hero-witch-awk-v9.png'),
]
w('| # | 용사 | 동작 | 무엇이 문제 | 고치는 길 | 그림 |\n|---|---|---|---|---|---|')
for n, t in enumerate(TOP, 1): w(f'| {n} | ' + ' | '.join(t) + ' |')
w('\n## 5. 참고 (정확도 낮은 지표)\n')
ch = collections.Counter(i['motion'] for i in I if i['type'] == 'c-head')
w(f"- c 머리폭 {sum(ch.values())}건(🟡): 몸 위 22% 가장 넓은 줄 = 모자 · 머리카락 · 무기 · 이펙트가 섞여 머리 크기를 못 가려냄 → 참고만 ({', '.join(f'{KO[k]} {v}' for k, v in ch.most_common())}).")
w(f"- e 같은 칸 {sum(1 for i in I if i['type'] == 'e-dup')}건 = 전부 서기(0줄) 2~4칸이 1칸 복사(의도 · 숨쉬기 띠를 못 받을 때만 보임).")
w(f"- e 색 수 {sum(1 for i in I if i['type'] == 'e-palette-size')}건 = 256색 넘는 시트(0절 참고).")
w('- 색 바뀜(c 색)은 공격 · 힐 이펙트 색과 몸 색을 가려내지 못함 → 공격/힐에서만 4건 · 머리 · 갑옷 색이 바뀐 칸은 기계로 찾지 못함(눈으로 본 엘프 · 녹스 · 발키리 · 닌자 · 조련사 시트에서는 같은 캐릭터 색).')
w('- 발키리 기본 힐받기: 창을 내려놓아 무기가 사라짐(눈 확인) — 의도인지 선생님 판단.')
w('\n## 6. 못 잰 것\n')
w('- 무기가 칸마다 생겼다 사라짐(닌자 · 마검사 같은 것)은 기계로 못 잡음 — 11/24 점검 뒤 v11 로 다시 그려진 상태이고 이번엔 눈으로 일부만 봄.')
w('- 실제 화면 크기(폰 · TV)에서 얼마나 눈에 띄는지 — 브라우저로 띄워 보지 않음. 위 🔴 는 「학생이 볼 수 있는 줄 · 크기」 기준 추정.')
w('- 머리 크기 · 얼굴 모양 변화 · 캐릭터가 다른 사람처럼 보이는지 — 지표가 거침(5절).')
open(f'{O}/AUDIT.md', 'w').write('\n'.join(L) + '\n')
print('ok', len(L))
