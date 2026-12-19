"""eEcon paths vs the cached state of the Effective Paths sheet (row 5 of
'eEcon', 'eEcon Stones', 'eEcon Keys', 'eEcon Discount')."""
import json
import math
import time
from pathlib import Path

import pytest

from app.engine import default_metric, run_path
from app.paths import econ
from app.paths import econ_calc as C
from app.player import PlayerState

HERE = Path(__file__).parent
FX = json.loads((HERE / "fixtures" / "econ_sheet_state.json").read_text())
RICH = json.loads((HERE / "fixtures" / "econ_rich_player.json").read_text())["player"]
EXAMPLE = HERE.parent.parent / "examples" / "player.example.json"
MODELS = {m.id: m for m in econ.models()}


def first_step_rois(m, p):
    """ROI of every candidate in the first row (None = excluded), computed without the
    engine's exception guard so errors surface."""
    L = m.initial_levels(p)
    base = m.objective(p, L)
    out = {}
    for c in m.candidates:
        st = c.next_step(p, L)
        if not st:
            out[c.id] = None
            continue
        n, cost = st
        new = dict(L)
        new[c.id] += n
        val = m.objective(p, new)
        g = m.gain(p, L, new, base, val) if m.gain else val / base - 1
        roi = g / default_metric(m, p, cost)
        out[c.id] = roi if math.isfinite(roi) else None
    return base, out


def sheet_player():
    return PlayerState.from_dict(FX["player"])


def test_models_registered():
    assert set(MODELS) == {"econ.time", "econ.stones", "econ.keys", "econ.discount"}
    for m in MODELS.values():
        assert m.tab == "econ"
        assert all(c.purpose for c in m.candidates)
        assert len({c.id for c in m.candidates}) == len(m.candidates)


@pytest.mark.parametrize("pid", ["econ.time", "econ.stones", "econ.keys", "econ.discount"])
def test_first_row_matches_sheet(pid):
    exp = FX["expected"][pid]
    m = MODELS[pid]
    p = sheet_player()
    base, rois = first_step_rois(m, p)
    if "objective" in exp:
        assert base == pytest.approx(exp["objective"], rel=1e-9)
    assert set(exp["roi"]) == set(rois)
    for cid, e in exp["roi"].items():
        if e is None:
            assert rois[cid] is None, cid
        else:
            assert rois[cid] == pytest.approx(e, rel=1e-6, abs=1e-12), cid
    r = run_path(m, p)
    assert r["steps"][0]["candidate"] == exp["first"]


def test_discount_priority_and_bases():
    p = sheet_player()
    m = MODELS["econ.discount"]
    L = m.initial_levels(p)
    ctx = econ._ctx(p)
    assert econ._disc_priority(ctx, L) == FX["expected"]["econ.discount"]["priority"]
    bases = econ._disc_bases(ctx)
    # sheet: CA5 / CE5 (remaining lab coins / module coins); lab table differs by <0.1% from the xlsx cache
    assert bases["Laboratory"] == pytest.approx(FX["expected"]["econ.discount"]["bases"]["Laboratory"], rel=1e-3)
    assert bases["Module"] == pytest.approx(FX["expected"]["econ.discount"]["bases"]["Module"], rel=1e-4)


def test_example_player_fast():
    p = PlayerState.from_dict(json.loads(EXAMPLE.read_text()))
    for m in MODELS.values():
        run_path(m, p)                      # warm the table caches
        t = time.perf_counter()
        r = run_path(m, p)
        dt = (time.perf_counter() - t) * 1000
        assert dt < 200, (m.id, dt)
        assert r["steps"], m.id


def test_rich_player_all_candidates():
    p = PlayerState.from_dict(RICH)
    for m in MODELS.values():
        base, rois = first_step_rois(m, p)
        assert base > 0
        r = run_path(m, p)
        assert r["steps"]
    _, rois = first_step_rois(MODELS["econ.time"], p)
    assert rois["lab:Black Hole Coin Bonus"] > 0 and rois["lab:Golden Tower Duration"] > 0
    _, rois = first_step_rois(MODELS["econ.stones"], p)
    for k in ("uw:gt_mult", "uw:gt_gc", "uw:bh_cd", "uw:dw_qty", "stone:bac", "tier:bhd", "unlock:wa"):
        assert rois[k] and rois[k] > 0, k
    assert rois["uw:cd_sync"] is None and rois["tier:gcomp"] is None


def test_keep_uw_cd_synced_switches_candidates():
    d = json.loads(json.dumps(RICH))
    d["settings"]["extra"]["econ_keep_uw_cd_synced"] = True
    p = PlayerState.from_dict(d)
    _, rois = first_step_rois(MODELS["econ.stones"], p)
    assert rois["uw:cd_sync"] > 0
    assert rois["uw:gt_cd"] is None and rois["uw:bh_cd"] is None and rois["uw:dw_cd"] is None


def test_lookahead_gc_unlock():
    """Locked GT+ (Golden Combo = -1): ROI is the best over the UW+ lookahead, one level per step."""
    d = json.loads(json.dumps(RICH))
    d["uw_plus"] = {}
    p = PlayerState.from_dict(d)
    m = MODELS["econ.stones"]
    L = m.initial_levels(p)
    assert L["uw:gt_gc"] == -1
    n, cost = next(c for c in m.candidates if c.id == "uw:gt_gc").next_step(p, L)
    assert n == 1 and cost.stones > 0


def test_sheet_quirks_toggle():
    d = json.loads(json.dumps(RICH))
    d["cards"]["Intro Sprint"]["mastery_unlocked"] = True
    d["uws"].pop("Golden Tower")
    d["uw_plus"] = {}
    on = first_step_rois(MODELS["econ.time"], PlayerState.from_dict(d))[1]["lab:Intro Sprint Mastery"]
    d["settings"]["extra"]["econ_sheet_quirks"] = False
    off = first_step_rois(MODELS["econ.time"], PlayerState.from_dict(d))[1]["lab:Intro Sprint Mastery"]
    assert on is not None and off is not None and on != off


def _naive_sync(*a):
    hasgt, gtm, gtd, gtcd, gtgc, hasbh, bhm, bhd, bhcd, hasdw, dwm, dwd, dwcd, hasgb, gbm, gbd, gbcd = a
    n = {"gt": int(gtcd) if hasgt else 1, "bh": int(bhcd) if hasbh else 1,
         "dw": int(dwcd) if hasdw else 1, "gb": int(gbcd) if hasgb else 1}
    has = {"gt": hasgt, "bh": hasbh, "dw": hasdw, "gb": hasgb}
    dur = {"gt": gtd, "bh": bhd, "dw": dwd, "gb": gbd}
    mul = {"gt": gtm * gtgc, "bh": bhm, "dw": dwm, "gb": gbm}
    blocks = []
    for k in n:
        if not has[k]:
            continue
        w = max([math.gcd(n[k], n[j]) for j in n if j != k and has[j]] + [1])
        vec = [1.0 if r <= n[k] - dur[k] else mul[k] for r in range(1, n[k] + 1)]
        blocks.append([sum(vec[r::w]) / len(vec[r::w]) for r in range(w)])
    if not blocks:
        return 1.0
    per = 1
    for b in blocks:
        per = per * len(b) // math.gcd(per, len(b))
    return sum(math.prod(b[i % len(b)] for b in blocks) for i in range(per)) / per


@pytest.mark.parametrize("args", [
    (True, 10, 20, 120, 1.0, True, 6, 30, 90, False, 1, 0, 1, False, 1, 0, 1),
    (True, 13, 64.5, 345.2, 1.2, True, 3.5, 64, 345.2, True, 2.1, 24, 345.2, True, 3, 43, 222),
    (True, 5, 300, 1, 1.0, True, 2, 15, 200, True, 1.5, 8, 300, False, 1, 0, 1),
])
def test_sync_matches_naive(args):
    assert C.epc_sync(*args) == pytest.approx(_naive_sync(*args), rel=1e-12)
