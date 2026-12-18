"""선생님 선택 읽기 — 채팅 명령 한 줄 → Selection.

예)
  M1-1-02 기본
  M1-1-02 몬스터 1,2 소레이드 열쇠 M1-1-01-P03,M1-1-01-P05 켜고 OX 지난 켜고
  M1-1-02~04 🌱 중심 던전 d05
  C2-1-03 P01,P05,P09 도전 더하기 다시 뽑기 계속
  M2-3 전체 (층 전체)

모르는 낱말은 버리지 않고 Selection.unknown 에 모아 검사 보고에 ⛔ 로 적는다
(잘못 읽은 채로 만들지 않기 — 「검사는 막기만 하고 고치지 않는다」).
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field, asdict

# 학습지에 실을 상자 (00-6 §3 ④ · 00-7 F3). 기본값 = 🔁 전시 확인 · 👑 보스 · ⭕ OX 오늘
BOX_DEFAULT = {
    "recall": True,     # 🔁 전시 확인
    "boss": True,       # 👑 보스(형성평가)
    "ox_today": True,   # ⭕ OX 오늘
    "ox_past": False,   # ⭕ OX 지난
    "key": False,       # 🔑 입장 열쇠
    "check": False,     # ✔ 개념 체크
    "challenge": False, # 🔥 도전(여유) 문제
    "memo": True,       # 풀이 · 메모 공간
}
BOX_WORDS = {
    "열쇠": "key", "입장열쇠": "key", "🔑": "key",
    "전시": "recall", "전시확인": "recall", "지난방확인": "recall", "🔁": "recall",
    "보스": "boss", "형성평가": "boss", "👑": "boss",
    "ox": "ox_today", "ox오늘": "ox_today", "오늘ox": "ox_today", "⭕": "ox_today",
    "ox지난": "ox_past", "지난ox": "ox_past",
    "개념체크": "check", "체크": "check", "✔": "check",
    "도전": "challenge", "여유": "challenge", "도전문제": "challenge",
    "메모": "memo",
}
ON_WORDS = ("켜", "넣", "더", "+", "포함", "추가")
OFF_WORDS = ("끄", "꺼", "빼", "-", "없이", "제외")


@dataclass
class Selection:
    rooms: list[str] = field(default_factory=list)
    problems: list[str] = field(default_factory=list)    # 명시한 문항 id(P·짧은 꼴은 방에 붙여 풂)
    monsters: list[int] = field(default_factory=list)    # 몬스터 번호(원고 번호)
    soraid: bool | None = None                           # None = 기본(넣음)
    level: str = "mix"                                   # mix · basic · plus
    boxes: dict = field(default_factory=lambda: dict(BOX_DEFAULT))
    keys: list[str] = field(default_factory=list)        # 🔑 열쇠로 쓸 문항 id
    dungeon: str = "auto"                                # auto · d01~d12
    seed: int = 1
    outputs: list[str] = field(default_factory=lambda: ["worksheet", "answers", "pack", "teacher"])
    go_on: bool = False                                  # ⚠ 있어도 계속(3-A)
    hours: int = 0                                       # ⏱ 수업 짜기: 몇 시간으로(1~3) · 0 = 자동(12-18: 넘치면 2시간 · 3시간)
    hour: int = 1                                        # 그중 몇 시간째
    frame: str = "concept"                               # concept(개념 나눠 가기) · rush(진도 먼저 문제 몰아)
    opt_set: bool = False                                # 유제를 말로 정했는지(시간 수보다 앞섬)
    with_opt: bool = False                               # ⏩ 유제(opt) 모두 넣기 — 「유제 넣고」 · 여러 시간 수업
    wave: str = "off"                                    # 🌊 파도: off · auto(추천 배치) · pick(고른 문항)
    wave_items: list[str] = field(default_factory=list)  # 파도로 끼울 성채 문항 id
    castle_mode: str = "expedition"                      # 🏰 성채 수업: expedition(원정) · quest(의뢰) · free(자유 도전)
    progress: str = ""                                   # 🏰 우리 반 진도(배운 마지막 차시 id) — 뒤 문항은 🔒 표시만
    due: str = ""                                        # 📜 의뢰 마감(예: 12-19)
    done: list[str] = field(default_factory=list)        # 📍 진도 모드: 앞 시간에 이미 한 문항 id(「이어서 …」) — 남은 것만 남은 시간으로
    text: str = ""
    unknown: list[str] = field(default_factory=list)

    def to_dict(self):
        return asdict(self)


ROOM_TOK = re.compile(r"^([MC]\d-\d+-(?:\d{2}|[A-Z]))(?:~(?:([MC]\d-\d+-)?(\d{2})))?$")
FLOOR_TOK = re.compile(r"^([MC]\d-\d+)(?:층)?$")
WAVE_TOK = re.compile(r"^[MC]\d-\d+-[A-Z]-[A-Z]\d{2}(?:@\d+)?$")   # @n = 몬스터 n 뒤에
ITEM_TOK = re.compile(r"^(?:([MC]\d-\d+-\d{2})-)?([PF]\d{2})$")
DUN_NAMES = {"이끼": "d01", "화산": "d02", "얼음": "d03", "사막": "d04", "난파선": "d05", "버섯": "d06",
             "태엽": "d07", "도서관": "d08", "천문대": "d09", "그림자": "d10", "구름": "d11", "장난감": "d12"}


def _split(text: str) -> list[str]:
    t = text.replace("，", ",").replace("·", ",").replace("、", ",")
    t = re.sub(r"\s*,\s*", ",", t)
    return [w for w in re.split(r"\s+", t.strip()) if w]


def parse(text: str, store=None) -> Selection:
    sel = Selection(text=text)
    words = _split(text)
    i = 0
    pending_box: list[str] = []   # 「열쇠 켜고」처럼 뒤에 켜/끄 가 오는 상자
    last_box = None

    def apply_pending(on: bool):
        for b in pending_box:
            sel.boxes[b] = on
        pending_box.clear()

    while i < len(words):
        w = words[i]
        lw = w.lower().rstrip(".")
        nxt = words[i + 1] if i + 1 < len(words) else ""
        # 방 · 범위 · 층 전체
        parts = lw.upper().split(",")
        if all(ROOM_TOK.match(p) for p in parts):
            for p in parts:
                m = ROOM_TOK.match(p)
                start = m.group(1)
                if m.group(3):
                    pre = start.rsplit("-", 1)[0] + "-"
                    if m.group(2) and m.group(2) != pre:
                        sel.unknown.append(f"{w} (층이 다른 범위)")
                        continue
                    a, b = int(start.rsplit("-", 1)[1]), int(m.group(3))
                    sel.rooms += [f"{pre}{n:02d}" for n in range(a, b + 1)]
                else:
                    sel.rooms.append(start)
            i += 1
            continue
        if FLOOR_TOK.match(w.upper()) and nxt in ("전체", "층전체"):
            fl = FLOOR_TOK.match(w.upper()).group(1)
            if store is None:
                sel.unknown.append(w)
            else:
                sel.rooms += [r for r in store.order if r.startswith(fl + "-") and not store.is_castle(r)]
            i += 2
            continue
        # 🏰 성채 수업: 방식 · 진도 · 마감 · 성채 문항 id(전체 꼴)
        if lw in ("원정", "다같이원정", "⚔원정"):
            sel.castle_mode = "expedition"; i += 1; continue
        if lw in ("의뢰", "의뢰게시판", "과제", "📜의뢰"):
            sel.castle_mode = "quest"; i += 1; continue
        if lw in ("자유", "자유도전", "안내", "🗺자유"):
            sel.castle_mode = "free"; i += 1; continue
        if lw == "진도" and re.fullmatch(r"[MC]\d-\d+-\d{2}", nxt.upper()):
            sel.progress = nxt.upper(); i += 2; continue
        if lw in ("이어서", "한문제") and nxt and all(ITEM_TOK.match(p) or WAVE_TOK.match(p) for p in nxt.upper().split(",")):
            sel.done += nxt.upper().split(","); i += 2; continue
        if lw == "마감" and re.fullmatch(r"\d{1,2}-\d{1,2}", nxt):
            sel.due = nxt; i += 2; continue
        if all(re.fullmatch(r"[MC]\d-\d+-[A-Z]-[A-Z]\d{2}", p) for p in w.upper().split(",")):
            sel.problems += w.upper().split(","); i += 1; continue
        # 문항 id
        if all(ITEM_TOK.match(p) for p in w.upper().split(",")):
            sel.problems += w.upper().split(",")
            i += 1
            continue
        # 🌊 파도: 「파도」「+파도」= 추천 배치 · 「파도 M1-1-A-A05,M1-1-B-B02」= 고른 문항 · 「-파도」「파도 끔」= 없음
        if lw.lstrip("+-") in ("파도", "🌊", "🌊파도", "파도식"):
            if lw.startswith("-") or nxt in ("끔", "끄고", "빼고", "없이", "꺼"):
                sel.wave = "off"; i += 1 if lw.startswith("-") else 2; continue
            if nxt and all(WAVE_TOK.match(x) for x in nxt.upper().split(",")):
                sel.wave = "pick"; sel.wave_items += nxt.upper().split(","); i += 2; continue
            sel.wave = "auto"; i += 2 if nxt in ("켜", "켜고", "추천", "넣고") else 1; continue
        if lw in ("몬스터", "문제") and re.fullmatch(r"[\d,]+", nxt):
            sel.monsters += [int(x) for x in nxt.split(",") if x]
            i += 2
            continue
        if lw == "몬스터" and nxt.startswith("무리"):   # 「몬스터 무리」 = 소레이드의 보이는 이름
            lw, i = "소레이드", i + 1
            nxt = words[i + 1] if i + 1 < len(words) else ""
        if lw.startswith("소레이드") or lw == "무리":
            sel.soraid = not any(o in lw + nxt for o in OFF_WORDS)
            i += 2 if any(o in nxt for o in ON_WORDS + OFF_WORDS) else 1
            continue
        m_h = re.fullmatch(r"([1-3])시간", lw)
        if m_h:
            sel.hours = int(m_h.group(1))
            if sel.hours > 1 and not sel.opt_set:
                sel.with_opt = True
            i += 1; continue
        m_h = re.fullmatch(r"([1-3])(?:시간)?(?:째|번째|교시)", lw)
        if m_h:
            sel.hour = int(m_h.group(1)); i += 1; continue
        if lw in ("몰아", "진도먼저", "문제몰아"):
            sel.frame = "rush"; i += 1; continue
        if lw in ("개념나눠", "개념나눠가기", "나눠가기"):
            sel.frame = "concept"; i += 1; continue
        if lw in ("유제", "⏩유제", "+유제", "-유제"):
            sel.with_opt = not (lw.startswith("-") or any(o in nxt for o in OFF_WORDS))
            sel.opt_set = True
            i += 2 if any(o in nxt for o in ON_WORDS + OFF_WORDS) else 1; continue
        if lw in ("기본", "기본세트"):
            i += 1
            continue
        if lw in ("🌱", "기초") or (lw == "🌱중심"):
            sel.level = "basic"; i += 2 if nxt == "중심" else 1; continue
        if lw in ("🔥", "도전더하기") or (lw == "도전" and nxt == "더하기"):
            sel.level = "plus"; sel.boxes["challenge"] = True
            i += 2 if nxt == "더하기" else 1; continue
        if lw in ("섞음", "섞어서"):
            sel.level = "mix"; i += 1; continue
        if lw == "던전" and nxt:
            d = nxt.lower()
            if re.fullmatch(r"d\d\d", d):
                sel.dungeon = d
            elif d in ("랜덤", "🎲", "auto"):
                sel.dungeon = "auto"
            else:
                hit = [v for k, v in DUN_NAMES.items() if k in d]
                if hit:
                    sel.dungeon = hit[0]
                else:
                    sel.unknown.append(f"던전 {nxt}")
            i += 2
            continue
        if lw in ("다시", "다시뽑기", "🔁뽑기"):
            sel.seed += 1
            i += 2 if nxt == "뽑기" else 1
            continue
        if lw in ("씨앗", "seed") and nxt.isdigit():
            sel.seed = int(nxt); i += 2; continue
        if lw in ("계속", "계속해", "계속해서"):
            sel.go_on = True; i += 1; continue
        if lw.endswith("만") and lw[:-1] in ("학습지", "앱팩", "팩", "정답"):
            sel.outputs = {"학습지": ["worksheet"], "앱팩": ["pack"], "팩": ["pack"], "정답": ["answers"]}[lw[:-1]]
            i += 1
            continue
        if lw in ("만들어", "만들기", "만들어줘", "만들어줘.", "해줘", "주세요", "고"):
            i += 1
            continue
        # 상자 켜고 끄기: 「+열쇠」「-OX」「열쇠 켜고」「OX 지난 켜고」「개념 체크 켜고」
        sign = None
        core = lw
        if core[:1] in "+-":
            sign, core = core[0] == "+", core[1:]
        joined = core
        if core in ("ox", "개념") and nxt.lower() in ("지난", "오늘", "체크"):
            joined = core + nxt.lower()
            i += 1
            nxt = words[i + 1] if i + 1 < len(words) else ""
        if joined in BOX_WORDS:
            box = BOX_WORDS[joined]
            last_box = box
            if joined == "열쇠" and nxt and all(ITEM_TOK.match(p) or re.match(r"^[MC]\d-\d+-\d{2}-P\d{2}$", p)
                                               for p in nxt.upper().split(",")):
                sel.keys += nxt.upper().split(",")
                sel.boxes["key"] = True
                i += 2
                continue
            if sign is not None:
                sel.boxes[box] = sign
            else:
                pending_box.append(box)
                if not any(o in nxt for o in ON_WORDS + OFF_WORDS):
                    apply_pending(True)
            i += 1
            continue
        if pending_box and any(o in lw for o in ON_WORDS):
            apply_pending(True); i += 1; continue
        if pending_box and any(o in lw for o in OFF_WORDS):
            apply_pending(False); i += 1; continue
        if not pending_box and lw in ("켜", "켜고", "켜줘", "넣고", "넣어", "넣어줘", "더하고", "포함"):
            i += 1; continue      # 「열쇠 M1-1-01-P03 켜고」 처럼 이미 켠 상자 뒤
        if not pending_box and last_box and lw in ("끄고", "꺼", "꺼줘", "빼고", "빼", "빼줘", "없이"):
            sel.boxes[last_box] = False; i += 1; continue
        sel.unknown.append(w)
        i += 1
    apply_pending(True)
    # 같은 방 두 번 → 한 번
    seen = set()
    sel.rooms = [r for r in sel.rooms if not (r in seen or seen.add(r))]
    return sel
