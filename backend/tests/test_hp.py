"""Tests of the "hp" tab (eHP, eHP Stone, eHP Keys, eRegen ports).

Expected numbers are the cached values of the spreadsheet copy (row 5 =
current state of the copy's player: all levels 0, see
fixtures/hp_sheet_state.json).
"""
import copy
import json
import math
from pathlib import Path

import pytest

from app.engine import default_metric, run_path
from app.paths import hp
from app.paths import hp_common as hc
from app.player import PlayerState

FIX = Path(__file__).parent / "fixtures" / "hp_sheet_state.json"
EXAMPLE = Path(__file__).resolve().parents[2] / "examples" / "player.example.json"


def _sheet_player(**extra) -> PlayerState:
    d = json.loads(FIX.read_text())
    d.pop("_comment", None)
    for k, v in extra.items():
        d[k] = v
    return PlayerState.from_dict(d)


def _models():
    return {m.id: m for m in hp.models()}


def first_step(model, p):
    """value and per-candidate ROI of the first step (= sheet row 5)."""
    L = model.initial_levels(p)
    base = model.objective(p, L)
    out = {}
    for c in model.candidates:
        st = c.next_step(p, L)
        if not st:
            continue
        n, cost = st
        new = dict(L)
        new[c.id] += n
        val = model.objective(p, new)
        g = model.gain(p, L, new, base, val) if model.gain else val / base - 1
        roi = g / default_metric(model, p, cost)
        if math.isfinite(roi):
            out[c.id] = (roi, val)
    return base, out


def test_models_registered():
    m = _models()
    assert list(m) == ["hp.time", "hp.stones", "hp.keys", "hp.regen"]
    assert [x.unit for x in m.values()] == ["days", "stones", "keys", "days"]
    assert all(x.tab == "hp" for x in m.values())
    for x in m.values():
        assert all(c.purpose for c in x.candidates)


def test_ehp_time_matches_sheet_row5():
    base, roi = first_step(_models()["hp.time"], _sheet_player())
    assert base == pytest.approx(5)                                     # eHP!DJ5
    assert set(roi) == {hp.H, hp.DA, hp.DP, hp.PMBA, hp.DE}             # non-blank EE5:FC5
    assert roi[hp.H][0] == pytest.approx(185.1428571, rel=1e-9)         # EE5
    assert roi[hp.DA][0] == 0                                           # EF5
    assert roi[hp.DP][0] == pytest.approx(0.04810955615, rel=1e-9)      # EG5
    assert roi[hp.DP][1] == pytest.approx(5.01002004, rel=1e-9)         # DN5
    assert roi[hp.DA][1] == pytest.approx(5)                            # DM5
    assert roi[hp.PMBA][0] == 0 and roi[hp.DE][0] == 0                  # EV5, EW5


def test_ehp_time_first_pick_is_health():
    p = _sheet_player()
    r = run_path(_models()["hp.time"], p)
    s = r["steps"][0]
    assert (s["name"], s["level_to"]) == ("Health", 1)                 # eHP!H6/I6
    assert s["value"] == pytest.approx(5.15)                           # eHP!O6
    assert s["cost"]["coins"] == 30                                    # eHP!E6


def test_ehp_keys_matches_sheet_row5():
    base, roi = first_step(_models()["hp.keys"], _sheet_player())
    assert base == pytest.approx(5)                                     # eHP Keys!CV5
    assert set(roi) == {hp.V_H, hp.V_DA, hp.V_DP}                      # DJ5 blank (no recovery)
    assert roi[hp.V_H] == pytest.approx((0.005, 5.25))                  # DG5, CY5
    assert roi[hp.V_DA] == pytest.approx((0, 5))                        # DH5, CZ5
    assert roi[hp.V_DP][0] == pytest.approx(0.0002512562814, rel=1e-9)  # DI5
    assert roi[hp.V_DP][1] == pytest.approx(5.025125628, rel=1e-9)      # DA5


def test_ehp_stone_and_regen_empty_like_sheet():
    p = _sheet_player()
    base, roi = first_step(_models()["hp.stones"], p)
    assert base == pytest.approx(5) and roi == {}                      # CS5; "Not seeing path?"
    _, roi = first_step(_models()["hp.regen"], p)
    assert roi == {}                                                   # eRegen: wall off -> all hidden
    inp = hc.HpInputs.from_player(p)
    assert hp._health_regen(inp, hp._regen_initial(p)) == pytest.approx(0.0005)   # eRegen!CG5


def test_stone_mastery_unlock():
    """eHP!BD26 = stone ROI of unlocking Health Mastery (0.2*(1+lvl)/750)."""
    p = _sheet_player(cards={"Health": {"level": 1, "active": True},
                             "Extra Defense": {"level": 1, "active": True}})
    _, roi = first_step(_models()["hp.stones"], p)
    assert roi[hp.U_HM][0] == pytest.approx(0.0002666666667, rel=1e-9)
    # Extra Defense lvl 1 = 5%, mastery at level 0 adds 0.7% (eHP Stone!DE5)
    assert roi[hp.U_EDM][0] == pytest.approx((0.95 / 0.943 - 1) / 1000, rel=1e-12)


def test_formulas_basics():
    assert hc.modstat("armor", "", 10) == 1
    assert hc.modstat("armor", "Common", 1) == pytest.approx(1.012)
    assert hc.ws_value("Health", 0) == 5
    assert hc.ws_value("Defense %", 10) == pytest.approx(0.05)
    assert hc.eph_ehp(10, 1, 0, 0.5, 0.4, 1, 1) == 10                   # SideHp floor of 1
    assert hc.eph_ehp(10, 1, 2, 1.5, 0.5, 1, 2) == pytest.approx(44)
    assert hc.vault_cost("Health", 1) == 10
    assert hc.next_uwp_cost(0) == 500


def _rich_player() -> PlayerState:
    return PlayerState.from_dict({
        "labs": {"Health": 50, "Defense Absolute": 40, "Defense %": 20, "Wall Health": 10, "Wall Regen": 5,
                 "Health Regen": 40, "Workshop Enhancements": 1, "Labs Speed": 30, "Labs Coin Discount": 50},
        "workshop": {"Health": 3000, "Defense Absolute": 2000, "Defense %": 150, "Wall Health": 300,
                     "Health Regen": 2000, "Max Recovery": 100},
        "cards": {"Health": {"level": 7, "active": True, "mastery_unlocked": True},
                  "Extra Defense": {"level": 5, "active": True}, "Fortress": {"level": 5, "active": True},
                  "Health Regen": {"level": 5, "active": True}},
        "modules": {"armor": {"rarity": "Legendary", "level": 180, "name": "Sharp Fortitude",
                              "substats": [{"name": "Defense %", "rarity": "Epic"},
                                           {"name": "Health Regen", "rarity": "Rare"}],
                              "assist": {"rarity": "Epic", "level": 100, "name": "x",
                                         "substats": [{"name": "Wall Health", "rarity": "Epic"}]},
                              "assist_unlocked": True, "assist_bonus_level": 5, "assist_substat_level": 3},
                    "core": {"rarity": "Epic", "level": 100, "substats": [{"name": "The Dome - Block", "value": 0.02}]}},
        "uws": {"The Dome": {"unlocked": 1, "Block": 5, "Amplification": 3, "Cooldown": 4},
                "Death Wave": {"unlocked": 1}},
        "vault": {"Health": 2},
        "perks": {"active": ["Max Health", "Defense %", "- Enemies Damage / - Damage", "Health Regen"]},
        "player": {"tier": 10, "dissonant_pbs": {"Defense": [3000, 2500, 2000]}},
        "settings": {"coin_per_hour": 5e7, "steps": 50,
                     "extra": {"hp_include_wall": True, "regen_include_wall": True, "hp_include_recovery": True}},
    })


@pytest.mark.parametrize("make", [lambda: PlayerState.from_dict(json.loads(EXAMPLE.read_text())), _rich_player])
def test_full_paths_fast(make):
    p = make()
    for m in hp.models():
        r = run_path(m, copy.deepcopy(p))
        assert r["compute_ms"] < 200, (m.id, r["compute_ms"])
        for s in r["steps"]:
            assert math.isfinite(s["roi"]) and s["metric"] > 0
            assert s["level_to"] == s["level_from"] + 1


def test_rich_player_paths_nonempty():
    p = _rich_player()
    res = {m.id: run_path(m, p) for m in hp.models()}
    assert all(len(r["steps"]) > 0 for r in res.values())
    # Dome Preservation is offered with the UW+ unlock price when locked
    stones = res["hp.stones"]["upgrades"]
    pres = next(u for u in stones if u["candidate"] == hp.D_PRES)
    assert pres["next_cost"]["stones"] == 500
