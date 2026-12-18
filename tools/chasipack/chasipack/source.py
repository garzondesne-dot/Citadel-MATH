"""① 원본 창고 읽기 — 문항 JSON 폴더에서 층마다 '가장 높은 판' 하나만 고른다.

버그 사례의 핵심 교훈: 사고 대부분은 판 · 파일 · 버전 사이 어긋남이었다.
그래서 여기서는
  * 층마다 버전 폴더(…-v1, -v1.1, -v1.2)를 숫자로 비교해 가장 높은 것 하나만 쓴다.
  * 그 폴더에 층 전체 파일(…-all.json / … 전체.json)이 없으면 ⛔ (조각 폴더만 있는 판).
  * 같은 폴더의 방 파일(C1-2-13.json)이 전체 파일 속 같은 방과 다르면 ⛔.
  * 읽은 파일마다 sha256 을 남겨 '만든 기록'에 적는다(같은 입력 → 같은 결과).
"""
from __future__ import annotations

import hashlib
import json
import os
import re
from dataclasses import dataclass, field

FOLDER_RE = re.compile(r"^([MC]\d-\d+)-v(\d+(?:\.\d+)*)$")
ROOM_RE = re.compile(r"^([MC])(\d)-(\d+)-([0-9]{2}|[A-Z])$")


def _vtuple(s: str) -> tuple[int, ...]:
    return tuple(int(x) for x in s.split("."))


def _canon(o) -> str:
    return json.dumps(o, ensure_ascii=False, sort_keys=True, separators=(",", ":"))


def _sha(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 16), b""):
            h.update(chunk)
    return h.hexdigest()


@dataclass
class FloorSource:
    floor: str            # "M1-1"
    folder: str           # "M1-1-v2"
    version: str          # "2"
    file: str             # 전체 파일 이름
    sha256: str
    skipped: list[str] = field(default_factory=list)  # 더 낮은 판 폴더


@dataclass
class Store:
    root: str
    rooms: dict[str, dict]                # 방 id → 방 JSON
    floors: dict[str, FloorSource]
    order: list[str]                      # 방 id 순서(권 · 층 · 방)
    problems: list[dict]                  # 읽기에서 생긴 ⛔/⚠ (검사 V0)
    titles: dict[str, str] = field(default_factory=dict)   # 일부만 받은 창고(웹): 안 받은 방의 제목

    def title(self, rid: str) -> str:
        if rid in self.titles:
            return self.titles[rid]
        r = self.rooms.get(rid)
        return r.get("title", "") if r else ""

    def room(self, rid: str) -> dict:
        if rid not in self.rooms:
            raise KeyError(f"없는 방: {rid}")
        return self.rooms[rid]

    def book_of(self, rid: str) -> str:
        return rid.split("-")[0]

    def is_castle(self, rid: str) -> bool:
        return not rid.split("-")[-1].isdigit()

    def prev_room(self, rid: str) -> str | None:
        """같은 권 안에서 바로 앞 '방'(성채 빼고)."""
        book = self.book_of(rid)
        lessons = [r for r in self.order if self.book_of(r) == book and not self.is_castle(r)]
        i = lessons.index(rid)
        return lessons[i - 1] if i > 0 else None

    def next_room(self, rid: str) -> str | None:
        book = self.book_of(rid)
        lessons = [r for r in self.order if self.book_of(r) == book and not self.is_castle(r)]
        i = lessons.index(rid)
        return lessons[i + 1] if i + 1 < len(lessons) else None

    def item(self, iid: str) -> tuple[dict, dict] | None:
        """문항 id(M1-1-02-P07 · …-F4) → (방, 문항)."""
        rid = "-".join(iid.split("-")[:3])
        r = self.rooms.get(rid)
        if not r:
            return None
        for p in r.get("problems", []) + r.get("boss", {}).get("items", []):
            if p["id"] == iid:
                return r, p
        return None


def _book_key(rid: str):
    m = ROOM_RE.match(rid)
    if not m:
        return (9, 9, 99, rid)
    kind, b, fl, no = m.groups()
    book = ({"M": 0, "C": 1}[kind], int(b))
    return (book, int(fl), no)


def load(root: str) -> Store:
    if not os.path.isdir(root):
        raise FileNotFoundError(f"문항 JSON 폴더가 없음: {root}")
    by_floor: dict[str, list[tuple[tuple[int, ...], str, str]]] = {}
    for name in os.listdir(root):
        m = FOLDER_RE.match(name)
        if m and os.path.isdir(os.path.join(root, name)):
            by_floor.setdefault(m.group(1), []).append((_vtuple(m.group(2)), m.group(2), name))

    rooms: dict[str, dict] = {}
    floors: dict[str, FloorSource] = {}
    problems: list[dict] = []
    for fl, cands in sorted(by_floor.items()):
        cands.sort()
        ver_t, ver, folder = cands[-1]
        path = os.path.join(root, folder)
        alls = [f for f in os.listdir(path) if f.endswith("-all.json") or f.endswith(" 전체.json")]
        if len(alls) != 1:
            problems.append({"level": "⛔", "code": "V0",
                             "msg": f"{folder}: 층 전체 파일이 {len(alls)}개 (정확히 1개여야 함) — 조각만 든 판은 쓰지 않음"})
            continue
        fpath = os.path.join(path, alls[0])
        with open(fpath, encoding="utf-8") as f:
            data = json.load(f)
        floors[fl] = FloorSource(fl, folder, ver, alls[0], _sha(fpath), [c[2] for c in cands[:-1]])
        for r in data.get("rooms", []):
            rid = r["room"]
            if not rid.startswith(fl + "-"):
                problems.append({"level": "⛔", "code": "V0", "msg": f"{folder}: 방 {rid} 가 층 {fl} 밖"})
                continue
            if rid in rooms:
                problems.append({"level": "⛔", "code": "V0", "msg": f"방 {rid} 가 두 번 나옴"})
            rooms[rid] = r
            # 같은 폴더의 방 파일과 전체 파일이 다르면 판 어긋남
            one = os.path.join(path, rid + ".json")
            if os.path.exists(one):
                with open(one, encoding="utf-8") as f:
                    single = json.load(f)
                if _canon(single) != _canon(r):
                    problems.append({"level": "⛔", "code": "V0",
                                     "msg": f"{folder}: {rid}.json 과 전체 파일 속 {rid} 가 다름(판 어긋남)"})
    order = sorted(rooms, key=_book_key)
    titles: dict[str, str] = {}
    meta = os.path.join(root, "_meta.json")
    if os.path.exists(meta):
        # 웹(서버판): 고른 방과 그 방이 쓰는 방만 받음. 순서 · 제목 · 판 기록은 전체 목록에서
        with open(meta, encoding="utf-8") as f:
            m = json.load(f)
        order = [r for r in m["order"]]
        titles = m.get("titles", {})
        for fl, fs in m.get("floors", {}).items():
            floors[fl] = FloorSource(fl, fs["folder"], fs["folder"].rsplit("-v", 1)[-1], fs["file"], fs["sha256"])
    return Store(root, rooms, floors, order, problems, titles)
