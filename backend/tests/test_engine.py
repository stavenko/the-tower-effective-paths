from app.engine import Candidate, Cost, PathModel, run_path
from app.player import PlayerState
from app import game_data as gd


def test_lab_table():
    assert gd.lab_cost("Game Speed", 1) == 300
    assert gd.lab_duration("Game Speed", 1) == 599
    assert gd.lab_max_level("Game Speed") >= 2


def _toy_model():
    def step(cost):
        return lambda p, lv: (1, Cost(coins=cost))
    cands = [
        Candidate("a", "A", "lab", "x", step(10)),
        Candidate("b", "B", "lab", "x", step(10)),   # same ROI as A -> A wins (leftmost)
        Candidate("c", "C", "lab", "x", step(1)),
    ]
    return PathModel(
        id="t.t", tab="econ", title="t", unit="coins", description="",
        candidates=cands,
        initial_levels=lambda p: {"a": 0, "b": 0, "c": 0},
        objective=lambda p, lv: (1 + 0.1 * lv["a"]) * (1 + 0.1 * lv["b"]) * (1 + 0.001 * lv["c"]),
    )


def test_greedy_and_tiebreak():
    p = PlayerState()
    p.settings.steps = 3
    p.settings.max_levels_per_upgrade = 1
    r = run_path(_toy_model(), p)
    names = [s["candidate"] for s in r["steps"]]
    assert names[0] == "a"          # 1%/coin beats c's 0.1%/coin; tie a/b -> a
    assert names == ["a", "b", "c"]  # limit 1 level per upgrade
