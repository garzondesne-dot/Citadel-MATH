"""던전 고르기 → 몬스터 자동 배치 (00-6 5-7 DG0~DG8 · 00-9).

앱의 랜덤 던전 표(data/dungeons.json · 앱 빌드에서 뽑음)를 그대로 읽고,
앱의 배치 규칙을 흉내 내어 팩에 그림 id 를 직접 적는다 → 종이와 화면이 같다.
  p번째 몬스터 = dXX:(p % 5) · 6번째부터 @h72 · 연속 문제(소레이드) @e · 룬 @r기호
  보스 = 그 던전 보스(같은 시트 5번 줄 또는 bossRef) · 룬 = 마지막 몬스터의 룬
"""
from __future__ import annotations

import hashlib
import json
import os
import re

HERE = os.path.dirname(__file__)
RUNE_RE = re.compile(r"[∪∩ᶜ⊂⊄∈∉∅⇒⇔→≠≤≥~±√π∞∑∫⊥∥△]")   # 앱 oU 와 같음


def _balance(t):
    """문항 JSON form 이 괄호 안에서 잘린 것(「y = √(ax」)을 닫아 준다."""
    t = t.strip()
    return t + ")" * max(0, t.count("(") - t.count(")"))


def table() -> dict:
    with open(os.path.join(HERE, "data", "dungeons.json"), encoding="utf-8") as f:
        return json.load(f)


def _h(*a) -> int:
    return int(hashlib.md5("|".join(map(str, a)).encode()).hexdigest()[:8], 16)


def rune_of(group: dict, room_no: str) -> str:
    for s in group["subs"]:
        p = s["p"]
        v0 = p["vers"][0]
        texts = [v0.get("q") or "", v0.get("ctx") or ""] + [st.get("q", "") for st in v0.get("steps", [])]
        for t in texts:
            m = RUNE_RE.search(t)
            if m:
                return m.group(0)
    return room_no


def choose(sel_dungeon: str, seed: int, used: dict[str, int], avoid: str | None) -> tuple[str, str]:
    """(던전 id, 어떻게 골랐나). used = 지금까지 만든 팩의 던전 쓴 횟수."""
    T = table()["dungeons"]
    if sel_dungeon != "auto":
        if sel_dungeon not in T:
            raise ValueError(f"없는 던전: {sel_dungeon}")
        return sel_dungeon, "선생님 고름"
    cands = sorted(T, key=lambda d: (used.get(d, 0), _h(seed, d)))
    if avoid and cands[0] == avoid and len(cands) > 1:
        return cands[1], f"🎲 가장 덜 쓴 던전 · 앞 방과 같아 한 번 다시 뽑음(DG3) · 씨앗 {seed}"
    return cands[0], f"🎲 가장 덜 쓴 던전 · 씨앗 {seed}"


def place(pack: dict, dungeon: str, how: str, seed: int) -> dict:
    T = table()
    d = T["dungeons"][dungeon]
    room_no = str(int(pack["rooms"][-1].split("-")[-1]))
    mons = []
    runes = []
    for p, g in enumerate(pack["groups"]):
        row = p % 5
        hue = (p // 5) * 72
        rune = rune_of(g, room_no)
        runes.append(rune)
        sprite = f"{dungeon}:{row}" + (f"@h{hue}" if hue else "") + ("@e" if g["kind"] == "soraid" else "") + f"@r{rune}"
        attack = (d.get("rowAttack") or [None] * 5)[row] or d["attack"][p % len(d["attack"])]
        name = d["names"][row]
        g["sprite"] = sprite
        g["mon_name"] = name
        g["attack"] = attack
        g["title"] = f"{g['label']} · {name}" + (f" ({_balance(g['form'])})" if g.get("form") else "")
        rr = (d.get("rune") or [])
        rpos = rr[row][0] if row < len(rr) and rr[row] and rr[row][0] else None
        g["print"] = {"src": d["src"], "cell": d["cell"], "row": row, "hue": hue, "rune": rune, "rune_pos": rpos}
        mons.append({"mid": g["mid"], "sprite": sprite, "name": name})
    last = runes[-1] if runes else room_no
    if d.get("boss") is not None:
        bsprite = f"{dungeon}:{d['boss']}@r{last}"
        bprint = {"src": d["src"], "cell": d["cell"], "row": d["boss"], "hue": 0, "rune": last,
                  "rune_pos": (d["rune"][d["boss"]][0] if len(d.get("rune", [])) > d["boss"] else None)}
    else:
        sheet, idx = d["bossRef"].split(":")
        bs = T["bossSheets"][sheet]
        bsprite = f"{d['bossRef']}@r{last}"
        bprint = {"src": bs["src"], "cell": bs["cell"], "row": int(idx), "hue": 0, "rune": last,
                  "rune_pos": (bs["rune"][int(idx)][0] if bs.get("rune") else None)}
    return {"id": dungeon, "name": d["name"], "how": how, "seed": seed, "theme": d["bg"],
            "boss_sprite": bsprite, "boss_name": d["bossName"], "boss_print": bprint,
            "boss_attack": d.get("bossAttack", []), "mons": mons}
