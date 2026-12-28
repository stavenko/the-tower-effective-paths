"""examples/player.full.json fills every canonical field: all paths must work on it."""
from __future__ import annotations

import json
import time
from pathlib import Path

from app.compute import compute_all
from app.player import PlayerState
from app.player_schema import normalize

ROOT = Path(__file__).resolve().parents[2]
FULL = ROOT / "examples" / "player.full.json"

# minimum number of steps per path (the Keys paths stop when the vault rows max out)
MIN_STEPS = {"econ.keys": 3, "hp.keys": 3}


def _load() -> PlayerState:
    return PlayerState.from_dict(json.loads(FULL.read_text()))


def test_full_player_all_paths():
    compute_all(_load())                                   # warm game-data caches
    p = _load()
    t = time.perf_counter()
    res = compute_all(p)
    elapsed = time.perf_counter() - t
    assert elapsed < 4, elapsed        # all variants of every path
    assert len({p["id"] for p in res["paths"]}) == 11
    st = res["settings"]
    mine = {**(st["extra"] or {}), "cost_mode": st["cost_mode"]}
    for r in res["paths"]:
        assert not r.get("error"), (r["id"], r.get("error"))
        if any(mine.get(k, v) != v for k, v in r["variant"].items()):
            continue                     # other variants: only checked for errors
        assert len(r["steps"]) >= MIN_STEPS.get(r["id"], 10), (r["id"], len(r["steps"]))
        assert all(s["roi"] > 0 for s in r["steps"]), r["id"]
    kinds = {}
    for r in res["paths"]:
        kinds.setdefault(r["id"], set()).update(s["candidate"].split(":")[0] for s in r["steps"])
    assert "uw" in kinds["econ.stones"] and "uw" in kinds["damage.stones"] and "uw" in kinds["hp.stones"]
    for sec in res["profile"]["sections"]:
        assert not sec.get("error") and sec["rows"], sec["id"]


def test_full_player_is_canonical():
    """Normalizing the example changes nothing: it already uses canonical keys only."""
    raw = json.loads(FULL.read_text())
    p = _load()
    for k in ("labs", "workshop", "workshop_plus", "uws", "uw_plus", "cards", "modules", "relics",
              "vault", "bots", "perks", "uw_targets", "lab_targets"):
        assert getattr(p, k) == raw[k], k
    for k, v in raw["player"].items():
        assert p.player[k] == v, k


def test_legacy_spellings_are_normalized():
    p = PlayerState.from_dict({
        "labs": {"labs speed": 10},
        "lab_targets": {"uw:Spotlight:Light Range": "Lo", "Damage": 20},
        "workshop": {"Recovery Package Chance": 30, "Max Amount": 5},
        "workshop_plus": {"Coin Bonus +": 7},
        "uws": {"Golden Tower": {"Multiplier": 3, "Golden Combo": 2, "targets": {"Duration": 5}},
                "Black Hole": {}},
        "cards": {"Coins Card": {"level": "Locked", "mastery": 2}, "Damage": {"level": 7, "mastery": True},
                  "Recovery Package": {"level": 3, "active": True}},
        "modules": {"generator": {"name": "x", "level": 100, "assist_bonus_stone": 4, "assist_substat_stone": 2,
                                  "assist": {"name": "y", "level": 50}},
                    "cannon": {"name": "z", "level": 100,
                               "assist": {"name": "w", "level": 10, "bonus_level": 3, "substat_level": 1,
                                          "rarity_cap": "Mythic"}}},
        "relics": {"Copper Badge": 1, "Coins": 0.1, "TS Coin Bonus": 1.2},
        "bots": {"Amplify Bot": {"Bonus": 2, "sync": True}},
        "perks": {"Damage": True, "selected": ["Bounce Shot"]},
        "player": {"tier": "12", "coin_multiplier": "x1.5", "dissonance_pbs": {"Defense": {"T1": 100, "3": 50}},
                   "tier_pbs": {"Tier 5": 3000}},
    })
    assert p.labs["Labs Speed"] == 10
    assert p.uw_targets == {"Spotlight": {"Light Range": -1}, "Golden Tower": {"Duration": 5}}
    assert p.lab_targets == {"Damage": 20}
    assert p.workshop == {"Package Chance": 30, "Max Recovery": 5}
    assert p.workshop_plus == {"Coin Bonus": 7}
    assert p.uws["Golden Tower"] == {"Multiplier": 3, "unlocked": True}
    assert p.uws["Black Hole"]["unlocked"] is False
    assert p.uw_plus["Golden Tower"] == {"Golden Combo": 2, "unlocked": True}
    assert p.cards["Coins"] == {"level": 1, "active": False, "mastery_unlocked": True}
    assert p.labs["Coins Mastery"] == 2
    assert p.cards["Damage"]["mastery_unlocked"] is True
    assert "Recovery Package Chance" in p.cards
    g, c = p.modules["generator"], p.modules["cannon"]
    assert (g["assist_bonus_level"], g["assist_substat_level"], g["assist_rarity_cap"]) == (4, 2, "Epic")
    assert (c["assist_bonus_level"], c["assist_substat_level"], c["assist_rarity_cap"]) == (3, 1, "Mythic")
    assert "bonus_level" not in c["assist"] and c["assist_unlocked"] is True
    assert p.relics == {"Damage": 0.03, "Coins": 0.1} and p.themes["TS Coin Bonus"] == 1.2
    assert p.bots["Amplify Bot"] == {"Bonus": 2, "unlocked": True, "synced": True}
    assert p.perks == {"enabled": True, "active": ["Bounce Shot", "Damage"]}
    pl = p.player
    assert pl["tier"] == 12 and pl["farming_tier"] == 12 and pl["coin_multiplier"] == 1.5
    assert pl["dissonant_pbs"]["Defense"][:3] == [100, 0, 50] and len(pl["dissonant_pbs"]["Attack"]) == 24
    assert "dissonance_pbs" not in pl and pl["tier_pbs"] == {"5": 3000}
    assert pl["uws_unlocked"] == 1 and pl["uwp_unlocked"] == 1 and pl["rend_unlocked"] is False
    # idempotent
    before = p.to_dict()
    assert normalize(p).to_dict() == before
