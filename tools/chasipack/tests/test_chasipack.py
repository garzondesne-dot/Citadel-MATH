"""python -m pytest tools/chasipack/tests -q  (문항 JSON 폴더가 없으면 건너뜀)"""
import os
import sys

import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from chasipack import apppack, assemble, checks, command, dungeon, pdf, source  # noqa: E402

SRC = os.environ.get("CHASIPACK_SRC", "/mnt/project-files/문항JSON")
pytestmark = pytest.mark.skipif(not os.path.isdir(SRC), reason="문항 JSON 폴더 없음")


@pytest.fixture(scope="module")
def store():
    return source.load(SRC)


def _pack(store, text):
    sel = command.parse(text, store)
    p = assemble.build(store, sel)
    d, how = dungeon.choose(sel.dungeon, sel.seed, {}, None)
    p["dungeon"] = dungeon.place(p, d, how, sel.seed)
    p["src"] = {}
    return sel, p


def test_source_one_version_per_floor(store):
    assert not [x for x in store.problems if x["level"] == "⛔"]
    assert len([r for r in store.order if not store.is_castle(r)]) >= 186


def test_parse():
    s = command.parse("M1-1-02~04 몬스터 1,3 소레이드 빼고 열쇠 M1-1-01-P03,M1-1-01-P05 켜고 OX 끄고 던전 난파선 다시 뽑기 계속")
    assert s.rooms == ["M1-1-02", "M1-1-03", "M1-1-04"]
    assert s.monsters == [1, 3] and s.soraid is False
    assert s.keys == ["M1-1-01-P03", "M1-1-01-P05"] and s.boxes["key"] and not s.boxes["ox_today"]
    assert s.dungeon == "d05" and s.seed == 2 and s.go_on and not s.unknown
    assert command.parse("M1-1-02 아무말").unknown == ["아무말"]


def test_boss_rules(store):
    _, p = _pack(store, "M1-1-02 1시간")
    ids = [b["id"] for b in p["boss"]]
    assert len(ids) == len(set(ids)) <= 8
    assert sum(1 for b in p["boss"] if b["b"].get("must")) == 1
    hp = [b["hp"] for b in p["boss"]]
    assert hp == sorted(hp, reverse=True)          # 체력 문항 먼저 → 보너스
    kinds = [b["kind"] for b in p["blocks"]]
    after = p["blocks"][kinds.index("boss") + 1:]   # 보스 뒤 = 🚪 확인 · ⚔ 선택 · 메모 · 🔥 별지 (🌱 본문 문제 없음)
    assert all(b.get("g", {}).get("layer", "base") != "base" for b in after if b["kind"] in ("monster", "soraid", "extra"))
    assert "gate" not in kinds and "shelter" not in kinds


def test_same_seed_same_result(store):
    _, a = _pack(store, "M2-3-17 씨앗 3")
    _, b = _pack(store, "M2-3-17 씨앗 3")
    assert [g["sprite"] for g in a["groups"]] == [g["sprite"] for g in b["groups"]]
    assert [o["id"] for o in a["ox_today"]] == [o["id"] for o in b["ox_today"]]


def test_app_pack_passes_w4(store):
    for rid in ("M1-1-02", "C1-6-34", "M1-4-40", "C2-3-30"):
        _, p = _pack(store, rid)
        app = apppack.build(p, store)
        bad = [f for f in pdf.check_app(app, p) if f["level"] == "⛔"]
        assert not bad, (rid, bad[:3])


def test_blocks_known_bad_room(store):
    # 예전 M1-3-27 은 원고가 고쳐져 깨끗해짐(12-12) → 다른 칸을 가리키는 글을 일부러 넣어 막는지 봄
    import copy
    _, p = _pack(store, "M1-2-15")
    p = copy.deepcopy(p)
    for bk in p["blocks"]:
        for g in [bk.get("g")] + [x.get("g") for x in bk.get("groups", []) if isinstance(x, dict)]:
            if isinstance(g, dict) and g.get("subs"):
                v0 = g["subs"][0]["p"]["vers"][0]
                v0["q"] = "몬스터 2 의 답을 써서 " + str(v0.get("q", ""))
                break
        else:
            continue
        break
    fs = checks.run(store, p, {})
    assert any(f["code"] == "V11" and f["level"] == "⛔" for f in fs)


def test_hours_auto_and_core(store):
    """12-18 카드 A: 시간 수를 안 말하면 다 넣고 필요한 만큼 시간(대개 2) · 「1시간」은 몬스터마다 첫 문제 + 형성평가."""
    _, a = _pack(store, "C2-2-21")
    assert a["hours"]["n"] >= 2 and a["hours"]["auto"]
    _, one = _pack(store, "C2-2-21 1시간")
    mons = [b for b in one["blocks"] if b["kind"] == "monster"]
    assert all(len(b["g"]["items"]) == 1 for b in mons)
    assert not any(b["kind"] == "soraid" for b in one["blocks"]) and any(b["kind"] == "boss" for b in one["blocks"])
    assert one["est"] <= one["minutes"]


def test_continue_from_done(store):
    """12-19 진도 모드: 「이어서 <한 문제>」 = 앞 시간에 한 것은 빼고 남은 것(못 한 문제 포함)으로 다음 시간을 짬."""
    _, h1 = _pack(store, "C2-2-21 2시간 1째")
    ids1 = h1["hours"]["plan"][0]["ids"]
    _, h2 = _pack(store, "C2-2-21 2시간 2째")
    ids2 = h2["hours"]["plan"][1]["ids"]
    # 앞 시간을 그대로 다 했으면 = 보통 2시간째와 같은 문제
    _, c2 = _pack(store, "C2-2-21 2시간 2째 이어서 " + ",".join(ids1))
    got = [p["id"] for g in c2["groups"] for p in g["items"] if not g.get("wave")]
    assert set(got) == set(ids2) and any(b["kind"] == "boss" for b in c2["blocks"])
    # 1시간째 마지막 문제를 못 했으면 → 2시간째 맨 앞 「지난 시간 이어서」
    _, c3 = _pack(store, "C2-2-21 2시간 2째 이어서 " + ",".join(ids1[:-1]))
    got3 = [p["id"] for g in c3["groups"] for p in g["items"]]
    assert ids1[-1] in got3 and c3["groups"][0].get("carry")
    assert not set(ids1[:-1]) & set(got3)


def test_release_1219_step_blank_rule_and_choices():
    """12-19 배포판 M-04 · M-06: 긴 답 빈칸은 밑줄로 채움 · 고르는 문제는 보기 붙임 · 집합 답 중괄호."""
    from chasipack import apppack, checks, render
    assert render.blank_ok("내림차순") and render.blank_ok("A = BQ + R")
    assert not render.blank_ok("분모와 분자에 모두 a − bi 를 곱한다")
    d = render._shape("두 식을 ( ) 으로 정리하고, ( ) 한다.", ["내림차순", "빠진 차수는 0 으로 채워 둔 채 계산"])
    assert d["ans"] == ["내림차순"] and "빠진 차수는 0" in d["plain"] and d["plain"].count("( )") == 1
    p = {"vers": [{"q": "옳은 것은?", "ch": ["가", "나"]}]}
    assert checks.print_text(p).endswith("① 가 ② 나")
    p = {"vers": [{"q": "알맞은 부등호를 쓰시오.", "ch": [">", "<"]}]}
    assert "①" not in checks.print_text(p)
    assert checks.choice_missing([{"id": "x", "text": "옳은 것은?", "ch": True}])
    ok, near = apppack._brace_split(["{3, 4, 5}", "3, 4, 5"], "{3, 4, 5}", "집합을 구하시오.")
    assert "3, 4, 5" not in ok and "{3, 4, 5}" in ok and near == ["3, 4, 5"]
    ok, near = apppack._brace_split(["{0}", "0"], "{0}", "집합 {0} 의 원소를 모두 쓰시오.")
    assert ok == ["0"] and not near
