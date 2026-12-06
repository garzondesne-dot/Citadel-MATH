#!/usr/bin/env python3
"""팩 조립기 맛보기 — 차시 설계(은행 id 목록) → 게임 팩 꼴 JSON (🌊 설계 2 방 · 2026-12-06)
다음 단계 「차시팩 만드는 프로그램」의 입력 꼴(LESSON-SPEC)을 정하려고 만든 작은 본보기다. 팩 꼴 = cm1lib.build 가 내는 것과 같다
(steps · mons.mN.vers[판][소문항] · boss.vers[판][문항] · tags · links). 문항은 은행 레코드의 vers[판] 을 그대로 옮긴다(고치지 않음).
실행: python3 assemble.py lessons/demo-m1-01-2.json  → out/pack-<차시 id>.json
"""
import json, sys, os, glob

def load_bank(d='out'):
    bank = {}
    for f in glob.glob(os.path.join(d, 'qb-*.json')):
        for r in json.load(open(f, encoding='utf8'))['records']: bank[r['id']] = r
    return bank

def assemble(spec, bank):
    err = []; steps = [dict(kind='intro', id='intro', title='도입 · 전시 확인', img='review', say=spec.get('intro', ''))]
    for c in spec['concepts']: steps.append(dict(kind='concept', **c))
    cids = {c['id'] for c in spec['concepts']}; mons = {}; used = set(); tmin = 3 + 5 * len(spec['concepts']); textra = 0
    for m in spec['mons']:
        rs = [bank[i] for i in m['items']]
        if not 1 <= len(rs) <= 4: err.append(f"{m['id']}: 소문항은 1 ~ 4개")
        ch = {r['chain']['id'] if r['chain'] else None for r in rs}
        if len(rs) > 1 and (len(ch) != 1 or None in ch):
            err.append(f"{m['id']}: 소문항 여러 개 = 같은 묶음(chain)의 단계여야 숫자가 이어짐")      # 🧩 같은 판 안 소문항 숫자 맞음
        elif len(rs) > 1 and [r['chain']['step'] for r in rs] != list(range(1, rs[0]['chain']['of'] + 1)):
            err.append(f"{m['id']}: 묶음 단계를 빠짐없이 순서대로")
        hard = any(r['level'] == '산' for r in rs)
        title = ('🌱 여유 문제 · ' if m.get('extra') else '') + m['title'] + (' ⛰' if hard else '')
        steps.append(dict(kind='monster', id=m['id'], title=title))
        mons[m['id']] = dict(title=title, sprite='', vers=[[r['vers'][v] for r in rs] for v in range(7)])
        t = sum(r['min'] for r in rs) + 1
        if m.get('extra'): textra += t
        else: tmin += t
        used.update(m['items'])
    bv = []
    for b in spec['boss']:
        r = bank[b['item']]
        if b['tag'] not in cids or (b.get('link') and b['link'] not in mons): err.append(f"형성평가 {b['item']}: tag · link 가 차시에 없음")
        if r['chain'] and r['chain']['step'] != r['chain']['of']: err.append(f"형성평가 {b['item']}: 묶음은 마지막 단계만(혼자 풀리는 완성 문항)")
        # 형성평가 판 v = 레코드 판 (v % 6) + 1 → 판 0(학습지 숫자)을 쓰지 않아 몬스터 답을 옮겨 적어도 맞지 않음(cm1lib shift 규칙)
        bv.append([r['vers'][v % 6 + 1] for v in range(7)])
    steps.append(dict(kind='boss', id='sum', title='형성평가'))
    tb = sum(bank[b['item']]['min'] for b in spec['boss']) + 2
    pack = dict(id=spec['id'], no=spec['no'], title=spec['title'], unit=spec['unit'], goal=spec['goal'], theme='', steps=steps, mons=mons,
                boss=dict(title='형성평가', sprite='', items=len(bv), hpItems=len(bv), tags=[b['tag'] for b in spec['boss']], links=[b.get('link', '') for b in spec['boss']],
                          vers=[[x[v] for x in bv] for v in range(7)]),
                img=[], video=[], pct=100)
    return pack, dict(min=round(tmin + tb, 1), extra=round(textra, 1), err=err, figs=sorted(i for i in used if bank[i]['fig'] != 'none'))

if __name__ == '__main__':
    spec = json.load(open(sys.argv[1], encoding='utf8')); pack, rep = assemble(spec, load_bank())
    out = f"out/pack-{spec['id']}.json"; json.dump(pack, open(out, 'w', encoding='utf8'), ensure_ascii=False, indent=1)
    n = sum(len(x) for m in pack['mons'].values() for x in m['vers']) + sum(len(x) for x in pack['boss']['vers'])
    print(f"{spec['id']} {spec['title']}: ⏱ {rep['min']}분(+여유 {rep['extra']}) · 몬스터 {len(pack['mons'])} · 형성평가 {pack['boss']['items']} · 문항 {n}줄 · 그림 도움 {rep['figs']} · 걸림 {len(rep['err'])} → {out}")
    for e in rep['err']: print('   ', e)
    sys.exit(1 if rep['err'] else 0)
