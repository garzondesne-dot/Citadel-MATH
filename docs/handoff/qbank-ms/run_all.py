#!/usr/bin/env python3
"""한 번에 돌리기: 단원 생성 → 독립 검산 → 씨앗을 바꿔 더 돌리기 (🌊 설계 2 방 · 2026-12-06)
실행: python3 run_all.py [씨앗 수(기본 12)]
단원을 더하면 UNITS_RUN 에 (단원 id, 생성 모듈, 검산 스크립트) 한 줄을 더한다.
"""
import sys, os, json, importlib, subprocess, tempfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import qblib

UNITS_RUN = [('m1-01', 'units.m1_01', 'verify/v_m1_01.py')]

def main(nseed=12):
    fail = 0
    for uid, mod, ver in UNITS_RUN:
        importlib.import_module(mod)
        recs, rep = qblib.write_unit(uid, 'out')
        fail += len(rep['bad']) + len(rep['lint']) + len(rep['warn'])
        fail += subprocess.run([sys.executable, ver, f'out/qb-{uid}.json']).returncode
        with tempfile.TemporaryDirectory() as tmp:          # 씨앗을 바꿔 다시 뽑아 검산(결과 파일은 남기지 않음)
            rows = 0; files = []
            for k in range(1, nseed + 1):
                recs, rep = qblib.build_unit(uid, qblib.SEED0 + k); rows += rep['rows']
                fail += len(rep['bad']) + len(rep['lint']) + len(rep['warn'])
                for x in (rep['bad'] + rep['lint'] + rep['warn'])[:5]: print('   씨앗', k, x)
                p = os.path.join(tmp, f's{k}.json'); json.dump(dict(records=recs), open(p, 'w', encoding='utf8'), ensure_ascii=False); files.append(p)
            print(f'{uid}: 씨앗 {nseed}개 · 문항 {rows}줄 더 뽑음 →', end=' ', flush=True)
            fail += subprocess.run([sys.executable, ver] + files).returncode
    print('✅ 모두 통과' if not fail else f'❌ 걸린 곳 있음({fail})')
    return 1 if fail else 0

if __name__ == '__main__': sys.exit(main(int(sys.argv[1]) if len(sys.argv) > 1 else 12))
