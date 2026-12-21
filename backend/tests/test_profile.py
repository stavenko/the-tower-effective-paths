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


def test_workshop_and_relics_grouped():
    p = PlayerState.from_dict(json.loads((EX.parent / "player.full.json").read_text()))
    ids = {s["id"]: s for s in build_profile(p)["sections"]}
    ws = {r["name"]: r for r in ids["workshop"]["rows"]}
    assert not any(n.startswith("Unlock") for n in ws)
    assert ws["Range"]["grp"] == "Атака" and ws["Range"]["level"] == p.workshop["Range"]
    assert ws["Wall Health"]["grp"] == "Защита"
    assert ws["Coin / Kill Bonus"]["grp"] == "Утилиты"
    assert {r["grp"] for r in ids["workshop_plus"]["rows"]} == {"Атака", "Защита", "Утилиты"}
    rel = {r["name"]: r for r in ids["relics"]["rows"]}
    assert rel["Damage"]["grp"] == "Атака" and rel["Coins"]["grp"] == "Утилиты"
