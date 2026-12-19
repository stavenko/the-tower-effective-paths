"""Damage tab (eDamage / eDamage Stone / eDamage Keys) vs. the cached xlsx.

Expected numbers are the cached row-5 values of the exported sheet
(v5.13.03) for the state in fixtures/damage_sheet_state.json. The export
writes very small ROI values as 0, so a sheet 0 matches |ROI| < 1e-9.
"""
import json
import random
import time
from pathlib import Path

import pytest

from app.engine import default_metric, run_path
from app.paths import damage
from app.paths import damage_calc as dc
from app.player import PlayerState

FIX = Path(__file__).parent / "fixtures"
ROOT = Path(__file__).resolve().parents[2]


def load(name):
    return PlayerState.from_dict(json.loads((FIX / name).read_text()))


def models():
    return {m.id: m for m in damage.models()}


def first_step_rois(model, p):
    lv = model.initial_levels(p)
    base = model.objective(p, lv)
    out = {}
    for c in model.candidates:
        st = c.next_step(p, lv)
        if not st:
            continue
        n, cost = st
        new = dict(lv)
        new[c.id] += n
        val = model.objective(p, new)
        gain = model.gain(p, lv, new, base, val) if model.gain else val / base - 1
        out[c.id] = gain / default_metric(model, p, cost)
    return base, out


def check(got: dict, expected: dict):
    assert set(got) == set(expected), (sorted(got), sorted(expected))
    for k, e in expected.items():
        if e == 0:
            assert abs(got[k]) < 1e-9, (k, got[k])
        else:
            assert got[k] == pytest.approx(e, rel=1e-6), k


def test_candidate_counts():
    m = models()
    assert len(m["damage.time"].candidates) == 46
    assert len(m["damage.keys"].candidates) == 19
    for model in m.values():
        assert all(c.purpose for c in model.candidates)
        assert len({c.id for c in model.candidates}) == len(model.candidates)


def test_edamage_time_row5():
    p = load("damage_sheet_state.json")
    base, rois = first_step_rois(models()["damage.time"], p)
    assert base == pytest.approx(3.12624, rel=1e-9)          # eDamage!FJ5
    check(rois, {
        "lab:Damage": 740.5714286,                            # GQ5
        "lab:Cash Bonus": 0,                                  # GZ5
        "lab:Critical Factor": 13.30367836,                   # HB5
        "lab:Super Crit Chance": 1.242173516e-05,             # HD5
        "lab:Attack Speed": 681.3257143,                      # HG5
        "lab:Range": 0,                                       # HJ5
        "lab:Super Tower Mastery": 0,                         # HO5
        "lab:Primary Module Bonus - Cannon": 0,               # ID5
        "lab:Primary Module Bonus - Core": 0,                 # IE5
        "lab:Dissonant Echo - Attack": 0,                     # IJ5 (8.8e-11)
        "lab:Dissonant Echo - Ultimate Weapons": 0,           # IK5
    })


def test_edamage_partial_recomputes():
    p = load("damage_sheet_state.json")
    c = dc.ctx_for(p)
    assert dc.edamage(c, {"lab:Critical Factor": 1}) == pytest.approx(3.1273632, rel=1e-9)     # FN5
    assert dc.edamage(c, {"lab:Super Crit Chance": 1}) == pytest.approx(3.126247488, rel=1e-9)  # FO5
    assert dc.edamage(c, {"lab:Attack Speed": 1}) == pytest.approx(3.183762816, rel=1e-9)       # FR5
    parts = {}
    dc.edamage(c, {}, parts)
    assert parts["EB"] == pytest.approx(1.002) and parts["EC"] == pytest.approx(1.012)


def test_edamage_stone_row5():
    p = load("damage_sheet_state.json")
    base, rois = first_step_rois(models()["damage.stones"], p)
    assert base == pytest.approx(3.12624, rel=1e-9)           # 'eDamage Stone'!FF5
    assert rois == {}                                         # no UWs / cards / assists: all blank


def test_edamage_keys_row5():
    p = load("damage_sheet_state.json")
    m = models()["damage.keys"]
    base, rois = first_step_rois(m, p)
    assert base == pytest.approx(3.12624, rel=1e-9)           # 'eDamage Keys'!DQ5
    check(rois, {
        "vault:Damage": 0.005,                                # EL5
        "vault:Critical Chance": 0.0002043912176,             # EN5
        "vault:Crit Factor": 5.988023952e-05,                 # EO5
        "vault:Super Crit Chance": 4.790419162e-06,           # EP5
        "vault:Super Crit Mult": 0,                           # EQ5
        "vault:Attack Speed": 0.0046,                         # ER5
        "vault:Multishot Chance": 0.004,                      # ES5
        "vault:Damage / Meter": 0,                            # ET5
        "vault:Rapid Fire Chance": 0.005648535565,            # EU5
        "vault:Bounce Shot Chance": 0.004,                    # EV5
        "vault:Ultimate Damage": 0,                           # EX5
    })
    c = dc.ctx_for(p)
    nxt = {"Crit Factor": 3.128112, "Super Crit Chance": 3.12638976, "Super Crit Mult": 3.12624,
           "Attack Speed": 3.27004704, "Multishot Chance": 3.2512896, "Rapid Fire Chance": 3.302826778,
           "Bounce Shot Chance": 3.2512896}                   # DU5:EB5
    for k, e in nxt.items():
        assert dc.edamage(c, {f"vault:{k}": 1}) == pytest.approx(e, rel=1e-9), k
    # DT5: the crit-chance quirk (+1% CC and +1% SCC)
    assert dc.edamage(c, {"vault:Critical Chance": 1, "_xscc": 0.01}) == pytest.approx(3.13262976, rel=1e-9)


@pytest.mark.parametrize("name", ["damage_sheet_state.json", "damage_rich_player.json"])
def test_memo_matches_direct(name):
    p = load(name)
    c = dc.ctx_for(p)
    rnd = random.Random(1)
    keys = list(c.base)
    for _ in range(300):
        v = {}
        for k in rnd.sample(keys, 4):
            v[k] = max(-1 if k.startswith("uw:") else 0, c.base[k] + rnd.choice([0, 1, 2]))
            if k.startswith("tier:"):
                v[k] = min(v[k], 4)
            if k.startswith("mastery:"):
                v[k] = min(v[k], 1)
        fresh = dc.build_ctx(p)
        assert dc.edamage_memo(c, v) == pytest.approx(dc.edamage(fresh, v), rel=1e-12)


def test_example_player_paths_fast():
    p = PlayerState.from_dict(json.loads((ROOT / "examples" / "player.example.json").read_text()))
    for m in damage.models():
        run_path(m, p)                                       # warm caches (game data tables)
    for m in damage.models():
        p2 = p.clone()
        t = time.perf_counter()
        r = run_path(m, p2)
        ms = (time.perf_counter() - t) * 1000
        assert ms < 200, (m.id, ms)
        if m.id != "damage.stones":                         # no UWs in the example
            assert r["steps"], m.id
            assert r["steps"][0]["roi"] > 0
            # once nothing positive is left the engine also takes ROI-0 steps (engine behaviour)
            assert all(s["roi"] >= 0 for s in r["steps"])


def test_rich_player_paths():
    p = load("damage_rich_player.json")
    res = {m.id: run_path(m, p) for m in damage.models()}
    for r in res.values():
        assert r["steps"]
        vals = [s["value"] for s in r["steps"]]
        assert vals == sorted(vals)                          # every step raises eDamage
    ids = {s["candidate"] for s in res["damage.stones"]["steps"]}
    assert any(i.startswith("uw:") for i in ids)


def test_lookahead_candidates():
    p = load("damage_rich_player.json")
    m = models()
    c = dc.ctx_for(p)
    sm = next(x for x in m["damage.time"].candidates if x.id == "lab:Spotlight Missiles")
    lv = m["damage.time"].initial_levels(p)
    n, cost = sm.next_step(p, lv)
    assert n == 18 - lv["lab:Spotlight Missiles"] and cost.seconds > 0
    # UW+ (more than 8 UWs owned): unlocked Kill Wall -> next level; locked Cover Fire ->
    # best tier of the lookahead (unlock cost + levels), possibly several levels at once
    st = m["damage.stones"]
    lv = st.initial_levels(p)
    assert c.uw_count == 9
    kw = next(x for x in st.candidates if x.id == "uw:Death Wave:Kill Wall")
    assert lv[kw.id] == 0 and kw.next_step(p, lv)[0] == 1
    cf = next(x for x in st.candidates if x.id == "uw:Smart Missiles:Cover Fire")
    n, cost = cf.next_step(p, lv)
    assert lv[cf.id] == -1 and n >= 1 and cost.stones >= dc.uwp_unlock_cost(c.uwp_count, 0)


def test_time_metric_modes():
    p = load("damage_sheet_state.json")
    from app.engine import Cost
    lab = Cost(coins=2_300_000, seconds=86400 * 6)
    farm = Cost(coins=2_300_000)
    for mode, e_lab, e_farm in [("DO", 1.0, 0.0), ("FTO", 1.0, 1.0), ("Max(D,FT)", 1.0, 1.0), ("D+FT", 2.0, 1.0)]:
        p.settings.cost_mode = mode
        assert damage.time_metric(p, lab) == pytest.approx(e_lab)
        assert damage.time_metric(p, farm) == pytest.approx(e_farm)
