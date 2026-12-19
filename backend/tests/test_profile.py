import json
from pathlib import Path

from app.player import PlayerState
from app.profile import build_profile

EX = Path(__file__).resolve().parents[2] / "examples" / "player.example.json"


def test_profile_builds_all_sections():
    p = PlayerState.from_dict(json.loads(EX.read_text()))
    prof = build_profile(p)
    ids = {s["id"]: s for s in prof["sections"]}
    for sid in ("labs", "workshop", "workshop_plus", "uws", "cards", "vault", "bots", "guardians"):
        assert sid in ids and not ids[sid].get("error"), (sid, ids[sid].get("error"))
        assert ids[sid]["rows"], sid
    labs = {r["name"]: r for r in ids["labs"]["rows"]}
    assert labs["Coins / Kill Bonus"]["level"] == 20
    assert labs["Coins / Kill Bonus"]["next_cost"] > 0
    assert abs(prof["totals"]["lab_coin_discount"] - 0.03) < 1e-9
    cards = {r["name"]: r for r in ids["cards"]["rows"]}
    assert cards["Coins"]["level"] == 3 and cards["Coins"]["value"]
