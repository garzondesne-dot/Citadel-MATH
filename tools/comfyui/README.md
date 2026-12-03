# ComfyUI 몬스터 스프라이트 생성기

기존 `art/mon-*.webp` 규격(3포즈 가로 시트: idle | attack | hurt, 투명 배경, 높이 418)으로 출력한다.

## 준비 (PC, 1회)
1. ComfyUI 실행 (`http://127.0.0.1:8188`)
2. `pip install pillow numpy`
3. `config.json` 의 `checkpoint`(필수), `lora`(선택)를 ComfyUI `models/` 에 있는 파일명으로 수정

## 실행
```
python gen_monsters.py --dry-run          # 워크플로 JSON만 저장해 확인
python gen_monsters.py --only test0       # 1마리 시험
python gen_monsters.py --variants 4       # 포즈당 후보 4장 (out/raw 에서 골라 이름 맞추고 --post-only)
python gen_monsters.py --post-only        # 후처리만 다시
```
몬스터는 `monsters.json` 에 `{"id","desc"}` 로 추가한다.

## 결과
- `out/raw/<id>-<pose>.png` 원본 (git 제외)
- `out/final/mon-<id>-v1.webp` 최종 시트 → 마음에 들면 `art/` 로 복사

## 튜닝
| 증상 | 조정 |
|---|---|
| 배경색이 남음 | `key_tolerance` ↑ (90→120) |
| 도트가 뭉개짐/너무 큼 | `pixel_grid` (160 기본, 96~200) |
| 색이 많음/적음 | `palette_colors` |
| 포즈 구분 약함 | `poses` 문구 수정, `--variants` |
