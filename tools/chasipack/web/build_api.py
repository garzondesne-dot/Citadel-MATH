"""서버판 자료 만들기: python web/build_api.py <문항JSON 폴더> <out 폴더> [--verify]

브라우저가 문항 원본 전체를 받지 않게, 차시(방)마다 「그 차시를 만들 때 엔진이 읽는 것만」 묶음으로 나눔.
  out/meta.json          방 순서 · 제목 · 판 기록(문항 글 없음) → 공개 파일과 함께 올려도 됨
  out/b/<방 id>.json     {rooms:[방 JSON], idx:[화면 3단계 목록]} → 비공개 KV 에만 올림
묶음 = 그 방 + 엔진이 실제로 읽은 앞 방들 + 같은 권 성채(단원평가)에서 이 방의 🌊 파도 후보 문항만.
--verify: 186차시 모두 「전체 자료로 만든 결과 = 묶음만으로 만든 결과」 인지 비교(다르면 실패).
"""
from __future__ import annotations

import json
import os
import shutil
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))
from chasipack import assemble, source, webapi  # noqa: E402


class Track(dict):
    """읽힌 방 id 를 적어 두는 사전."""
    def __init__(self, *a):
        super().__init__(*a)
        self.seen: set[str] = set()

    def __getitem__(self, k):
        self.seen.add(k)
        return super().__getitem__(k)

    def get(self, k, d=None):
        if k in self:
            self.seen.add(k)
        return super().get(k, d)


def commands(rid: str) -> list[str]:
    # 웹 화면이 흔히 만드는 명령들(읽는 방이 달라질 수 있는 갈래)
    if not rid.split("-")[-1].isdigit():   # 🏰 성채 수업(12-15)
        return [rid, f"{rid} 의뢰", f"{rid} 자유"]
    return [rid, f"{rid} 파도", f"{rid} 🌱 중심 파도", f"{rid} 도전 더하기 +열쇠 +ox지난 +개념체크"]


def clean(r: dict) -> dict:
    r = json.loads(json.dumps(r))
    if isinstance(r.get("src"), dict):
        r["src"].pop("drive_id", None)            # 드라이브 파일 id 는 싣지 않음
    return r


def main():
    src, out = sys.argv[1], sys.argv[2]
    verify = "--verify" in sys.argv
    st = source.load(src)
    shutil.rmtree(out, ignore_errors=True)
    os.makedirs(os.path.join(out, "b"))
    idx = {x["id"]: x for x in json.loads(webapi.rooms_index(src))}
    meta = {"order": st.order, "titles": {r: st.rooms[r].get("title", "") for r in st.order},
            "floors": {fl: {"folder": fs.folder, "file": fs.file, "sha256": fs.sha256} for fl, fs in st.floors.items()}}
    json.dump(meta, open(os.path.join(out, "meta.json"), "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
    lessons = [r for r in st.order if not st.is_castle(r)] + [r for r in st.order if st.is_castle(r)]   # 성채 = 성채 수업 묶음
    st.titles = dict(meta["titles"])          # 제목만 필요한 방은 묶음에 넣지 않음
    sizes = []
    for rid in lessons:
        tr = Track(st.rooms)
        real = st.rooms
        st.rooms = tr
        webapi._STORE.clear(); webapi._STORE[(src, tuple(sorted(os.listdir(src))))] = st
        try:
            for c in commands(rid):
                webapi.run(c, src); webapi.lesson_info(c, src)
            cands = {c["id"] for c in assemble.wave_candidates(st, rid)} if not st.is_castle(rid) else set()
        finally:
            st.rooms = real
            webapi.reset()
        seen = set(tr.seen) | {rid}
        prev = st.prev_room(rid) if not st.is_castle(rid) else None
        if prev:
            seen.add(prev)
        rooms = []
        for r in sorted(seen, key=st.order.index):
            room = clean(st.rooms[r])
            if st.is_castle(r) and r != rid:
                room["problems"] = [p for p in room.get("problems", []) if p["id"] in cands]
                room.pop("boss", None); room.pop("ox", None); room.pop("traps", None)
                if not room["problems"]:
                    continue
            rooms.append(room)
        b = {"rooms": rooms, "idx": [idx[rid]]}
        data = json.dumps(b, ensure_ascii=False, separators=(",", ":"))
        open(os.path.join(out, "b", rid + ".json"), "w", encoding="utf-8").write(data)
        sizes.append(len(data.encode()))
    print("묶음", len(lessons), "개 · 평균", round(sum(sizes) / len(sizes) / 1e3), "KB · 최대", round(max(sizes) / 1e3), "KB")
    if verify:
        bad = check(src, out, lessons, meta)
        print("같은 결과:", len(lessons) - len(bad), "/", len(lessons), "· 다름:", bad[:10])
        if bad:
            sys.exit(1)


def partial_root(out: str, rids: list[str], meta: dict) -> str:
    """브라우저가 하는 일과 같게: 묶음을 받아 층 파일로 적은 임시 폴더."""
    root = tempfile.mkdtemp(prefix="cp-part-")
    by: dict[str, dict] = {}
    for rid in rids:
        b = json.load(open(os.path.join(out, "b", rid + ".json"), encoding="utf-8"))
        for r in b["rooms"]:
            if r["room"] == rid and not rid.split("-")[-1].isdigit():
                by[rid] = r          # 성채 자기 묶음 = 전체 문항 · 원래 순서 (화면 useRooms 와 같게)
                continue
            have = by.setdefault(r["room"], r)
            if have is not r and source.ROOM_RE.match(r["room"]) and not r["room"].split("-")[-1].isdigit():
                ids = {p["id"] for p in have["problems"]}
                have["problems"] += [p for p in r["problems"] if p["id"] not in ids]
    floors: dict[str, list] = {}
    for r in by.values():
        floors.setdefault("-".join(r["room"].split("-")[:2]), []).append(r)
    for fl, rs in floors.items():
        fs = meta["floors"][fl]
        os.makedirs(os.path.join(root, fs["folder"]))
        json.dump({"rooms": rs}, open(os.path.join(root, fs["folder"], fl + "-all.json"), "w", encoding="utf-8"), ensure_ascii=False)
    json.dump(meta, open(os.path.join(root, "_meta.json"), "w", encoding="utf-8"), ensure_ascii=False)
    return root


def strip(o: str) -> dict:
    d = json.loads(o)
    for k in ("report",):
        d.pop(k, None)
    s = json.dumps(d, ensure_ascii=False)
    import re
    return re.sub(r"\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d", "T", s)


def check(src: str, out: str, lessons: list[str], meta: dict) -> list[str]:
    st = source.load(src)
    bad = []
    for i, rid in enumerate(lessons):
        nxt = st.next_room(rid) if not st.is_castle(rid) else None
        groups = [[rid]] + ([[rid, nxt]] if nxt and i % 5 == 0 and not st.is_castle(rid) else [])
        if st.is_castle(rid):   # 화면은 「진도 <차시>」의 묶음도 같이 받음 → 그 차시 묶음 속 성채 일부와 합쳐도 같아야 함
            k = st.order.index(rid)
            pv = [r for r in st.order[:k] if not st.is_castle(r) and st.book_of(r) == st.book_of(rid)]
            if pv:
                groups.append([pv[-1], rid])
        for g in groups:
            cas = st.is_castle(g[-1])
            cmd0 = (g[-1] + (f" 진도 {g[0]}" if len(g) > 1 else "")) if cas else (g[0] if len(g) == 1 else f"{g[0]}~{g[-1].split('-')[2]}")
            part = partial_root(out, g, meta)
            try:
                for c in ([cmd0, f"{cmd0} 의뢰 마감 12-19", f"{cmd0} 자유"] if cas else [cmd0, f"{cmd0} 파도", f"{cmd0} 🌱 중심 파도 +열쇠 +ox지난"]):
                    webapi.reset(); a = strip(webapi.run(c, src)); ai = webapi.lesson_info(c, src)
                    webapi.reset(); b = strip(webapi.run(c, part)); bi = webapi.lesson_info(c, part)
                    if a != b or ai != bi:
                        bad.append(c)
                        break
            except Exception as e:  # noqa: BLE001
                bad.append(f"{cmd0}: {type(e).__name__} {e}")
            finally:
                shutil.rmtree(part, ignore_errors=True)
                webapi.reset()
    return bad


if __name__ == "__main__":
    main()
