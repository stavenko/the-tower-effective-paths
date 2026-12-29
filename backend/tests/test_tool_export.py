"""The game's JSON export (tool_export.json) -> PlayerState."""
import json

import pytest

from app.compute import compute_all
from app.parsers import ParseError, parse_player_file
from app.parsers.tool_export import catalog


def _export(**over):
    c = catalog()
    research = [0] * 260
    research[c["labs"].index("Damage")] = 100
    research[c["labs"].index("Labs Coin Discount")] = 30
    research[c["labs"].index("Health Regen Mastery")] = 2
    golden = {"Unlocked": True, "Active": True, "Levels": [20, 19, 7, 25], "SelectedLevels": [20, 19, 7, 25],
              "PlusUnlocked": False, "PlusLevel": 0}
    off = {"Unlocked": False, "Active": False, "Levels": [0, 0, 0, 0], "SelectedLevels": [0, 0, 0, 0],
           "PlusUnlocked": False, "PlusLevel": 0}
    cards = c["cards"]
    d = {
        "ExportVersion": 1,
        "ResearchLevel": research,
        "UpgradeWorkshopLevel": [500, 99] + [0] * 18,
        "UpgradeWorkshopDefenseLevel": [6000, 6000] + [0] * 18,
        "UpgradeWorkshopUtilityLevel": [0, 0, 149] + [0] * 17,
        "EnhancementLevel": [62] + [0] * 19,
        "EnhancementDefenseLevel": [0] * 20,
        "EnhancementUtilityLevel": [0, 30] + [0] * 18,
        "CardLevel": [7 if n == "Coins" else 1 for n in cards],
        "CardUnlocked": [n == "Coins" for n in cards],
        "CardActive": [n == "Coins" for n in cards],
        "CardMasteryUnlocked": [n == "Coins" for n in cards],
        "UltimateWeaponLevel": [0] * 15 + [10, 3, 12] + [0] * 12,          # Golden Tower = slot 5
        "UltimateWeaponUnlocked": [False] * 5 + [True] + [False] * 4,
        "UltimateWeaponPlusLevel": [0] * 5 + [4] + [0] * 4,
        "UltimateWeaponPlusUnlocked": [False] * 5 + [True] + [False] * 4,
        "GoldenBotPresets": [golden, off, off], "FlameBotPresets": [off, off, off], "CurrentBotPreset": 0,
        "GuardianChipUnlocked": [True] + [False] * 9,
        "GuardianChipLevel": [20, 31, 7] + [0] * 27,
        "RelicsUnlocked": [0, 0, 2, 2] + [0] * 300,
        "ProfileRelics": [],
        "TowerUnlocked": [True, True, True], "TrackAvailable": [True, True],
        "HighestWaveThisTier": [0, 9000, 5000, 1200] + [0] * 36,
        "CurrentTier": 2,
        "DissonanceDamageBoost": [0.0, 5000.0, 4000.0] + [0.0] * 22,
        "LabSpeedUpSpeed": [4.0, 4.0, 5.0, 4.0, 4.0],
        "ModuleEquipped": [None, None, {"InfoIndex": 0, "CurrentRarity": 10, "Level": 0, "Effects": []}, None],
        "SlotLevels": [0, 0, 141, 0],
        "Vault": {"UnlockedGroups": [100], "UpgradesLevel": {}},
        "BattleHistory": [
            {"Tier": 2, "IsTournament": False, "RealTime": 7200.0, "CoinsEarned": 2e12},
            {"Tier": 2, "IsTournament": False, "RealTime": 3600.0, "CoinsEarned": 1e12},
            {"Tier": 2, "IsTournament": False, "RealTime": 60.0, "CoinsEarned": 9e15},     # too short
            {"Tier": 3, "IsTournament": False, "RealTime": 3600.0, "CoinsEarned": 9e15},   # other tier
        ],
    }
    d.update(over)
    return d


def _parse(d):
    return parse_player_file("tool_export.json", json.dumps(d).encode())


def test_export_fields():
    p = _parse(_export())
    assert p.labs["Damage"] == 100 and p.labs["Labs Coin Discount"] == 30
    assert p.labs["Health Regen Mastery"] == 2
    assert p.workshop["Damage"] == 500 and p.workshop["Health Regen"] == 6000
    assert p.workshop["Coin / Kill Bonus"] == 149
    assert p.workshop_plus["Damage"] == 62 and p.workshop_plus["Coin Bonus"] == 30
    gt = p.uws["Golden Tower"]
    assert gt["unlocked"] and (gt["Multiplier"], gt["Duration"], gt["Cooldown"]) == (10, 3, 12)
    assert not p.uws["Black Hole"]["unlocked"]
    assert p.uw_plus["Golden Tower"] == {"unlocked": True, "Golden Combo": 4}
    assert p.cards["Coins"] == {"level": 7, "active": True, "mastery_unlocked": True}
    assert p.cards["Damage"]["level"] == 1 and not p.cards["Damage"]["active"]
    gb = p.bots["Golden Bot"]          # save [secondary, range, cooldown, primary]
    assert gb["unlocked"] and (gb["Duration"], gb["Cooldown"], gb["Bonus"], gb["Range"]) == (25, 7, 20, 19)
    assert p.guardians["Bounty"] == {"unlocked": True, "Multiplier": 20, "Cooldown": 31, "Targets": 7}
    assert p.relics.get("Damage", 0) > 0 and p.relics.get("Coins", 0) > 0     # Copper / Silver Badge
    assert p.themes["TS Coin Bonus"] == pytest.approx(1 + 2 * 0.004 + 0.006)
    assert p.player["tier"] == 3 and p.player["farming_tier"] == 2 and p.player["wave"] == 5000
    assert p.player["dissonant_pbs"]["Attack"][:2] == [5000.0, 4000.0]
    assert p.settings.lab_speedup == 4.0
    assert p.settings.coin_per_hour == pytest.approx(1e12)
    assert p.modules["generator"]["level"] == 141 and p.modules["generator"]["rarity"] == "Ancestral"


def test_export_computes_all_paths():
    r = compute_all(_parse(_export()))
    assert len({p["id"] for p in r["paths"]}) == 11


def test_private_save_refused():
    with pytest.raises(ParseError, match="tool_export"):
        parse_player_file("playerInfo.dat", b"TDS1\x01" + b"\x00" * 64)


def test_cph_falls_back_to_current_round():
    d = _export()
    d.pop("BattleHistory", None)
    d["RealTimeThisRound"], d["CoinsEarnedThisRound"] = 3600.0, 2e12
    assert _parse(d).settings.coin_per_hour == 2e12


def test_calculators_present():
    r = compute_all(_parse(_export()))
    c = r["calc"]
    assert "error" not in c and c["uws"] and c["bots"] and len(c["bot_cd"]) == 5
    gb = next(b for b in c["bot_cd"] if b["bot"] == "Golden Bot")
    assert gb["lab_levels"][-1]["level"] == 25 and gb["medal"]["levels"][0]["value"] == 120


def test_workshop_levels_are_max_over_presets():
    d = _export()
    d["EnhancementLevel"] = [5, 0, 0]
    d["PresetEnhancementLevel"] = [5, 0, 0] + [0] * 17 + [3, 0, 70] + [0] * 17
    p = _parse(d)
    assert p.workshop_plus["Damage"] == 5 and p.workshop_plus["Critical Factor"] == 70


def test_global_profiles_are_variants():
    d = _export()
    d["PresetUpgradeWorkshopLevel"] = [500] + [0] * 19 + [900] + [0] * 19
    d["GlobalPresets"] = [{"PresetName": "Farm", "WorkshopIndex": 0, "CardsIndex": 0, "BotsIndex": 0, "ModulesIndex": 0, "GuardiansIndex": 0},
                          {"PresetName": "Power", "WorkshopIndex": 1, "CardsIndex": 0, "BotsIndex": 0, "ModulesIndex": 0, "GuardiansIndex": 0},
                          {"PresetName": "Copy", "WorkshopIndex": 1, "CardsIndex": 0, "BotsIndex": 0, "ModulesIndex": 0, "GuardiansIndex": 0}]
    p = _parse(d)
    assert [x["workshop"]["Damage"] for x in p.player["profiles"]] == [500, 900]   # duplicate dropped
    r = compute_all(p)
    assert [x["name"] for x in r["profiles"]] == ["Farm", "Power"]
    assert {x["variant"].get("profile") for x in r["paths"]} == {0, 1}
    assert set(r["profile_by"]) == {"0", "1"}


def test_sync_goal():
    from app.sync import build_sync, _is_synced, _synced_calls
    assert _is_synced({"gt": 180, "dw": 180, "bh": 90, "gb": 90})
    assert not _is_synced({"gt": 180, "dw": 180, "bh": 100, "gb": 90})
    assert not _is_synced({"gt": 150, "dw": 150, "bh": 50, "gb": 75})       # BH and bot apart
    assert _synced_calls({"gt": 180, "dw": 180, "bh": 90, "gb": 90}, 1800) == 11
    assert _synced_calls({"gt": 180, "dw": 180, "bh": 100, "gb": 90}, 1800) == 3     # t = 0, 900, 1800
    r = compute_all(_parse(_export()))
    assert "sync" in r
