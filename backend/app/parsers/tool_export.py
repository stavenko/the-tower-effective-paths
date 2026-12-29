"""Parser of the game's official JSON export (tool_export.json).

The game writes it on Settings -> Toggles -> External Tools Export (revealed by
tapping the Player ID five times). It is a flat JSON object with
"ExportVersion" and positional arrays (ResearchLevel, UpgradeWorkshopLevel,
CardLevel, UltimateWeaponLevel, ...). Positions are mapped to names by
data/sources/game_export/export_catalog.json (tools/extract_export_catalog.py).

The private save (playerInfo.dat, "TDS1" header) is encrypted and is not read.
"""
from __future__ import annotations

from collections import Counter
from functools import lru_cache
from typing import Any

from ..datafiles import load_json
from ..player import PlayerState, Settings

DISSONANCE_FIELDS = {"Attack": "DissonanceDamageBoost", "Defense": "DissonanceHealthBoost",
                     "Utility": "DissonanceCoinBoost", "Ultimate Weapon": "DissonanceUltDamageBoost"}


@lru_cache(maxsize=None)
def catalog() -> dict:
    return load_json("sources/game_export/export_catalog.json")


def is_tool_export(obj: Any) -> bool:
    return isinstance(obj, dict) and "ExportVersion" in obj


def _list(d: dict, key: str) -> list:
    v = d.get(key)
    return v if isinstance(v, list) else []


def _int(v, default=0) -> int:
    if isinstance(v, bool):
        return int(v)
    if isinstance(v, (int, float)):
        return int(v)
    return default


def _at(arr: list, i: int, default=0):
    return arr[i] if 0 <= i < len(arr) and arr[i] is not None else default


def _labs(d: dict, c: dict) -> dict[str, int]:
    out: dict[str, int] = {}
    for i, lv in enumerate(_list(d, "ResearchLevel")):
        name = _at(c["labs"], i, None)
        if name and _int(lv) > 0:
            out[name] = max(out.get(name, 0), _int(lv))
    return out


def _owned_levels(d: dict, key: str, width: int = 20) -> list[int]:
    """Bought level per slot: the max over the current loadout and every
    workshop preset (Preset<key> holds the presets back to back, 20 slots each);
    a preset can only use levels that were bought."""
    out = [_int(x) for x in _list(d, key)]
    pre = _list(d, "Preset" + key)
    for i, x in enumerate(pre):
        j = i % width
        if j >= len(out):
            out += [0] * (j + 1 - len(out))
        out[j] = max(out[j], _int(x))
    return out


# ------------------------------------------------------------------ global profiles
# A global preset (GlobalPresets) picks a workshop, cards, bots, modules and
# guardians preset. Levels bought are shared (the max over presets); a preset
# says which levels / items are switched on.

def _ws_preset(d: dict, c: dict, k: int) -> tuple[dict, dict]:
    out = []
    for part, cats in (("workshop", (("attack", "PresetUpgradeWorkshopLevel"), ("defense", "PresetUpgradeWorkshopDefenseLevel"),
                                     ("utility", "PresetUpgradeWorkshopUtilityLevel"))),
                       ("workshop_plus", (("attack", "PresetEnhancementLevel"), ("defense", "PresetEnhancementDefenseLevel"),
                                          ("utility", "PresetEnhancementUtilityLevel")))):
        lv = {}
        for cat, key in cats:
            for i, x in enumerate(_list(d, key)[k * 20:(k + 1) * 20]):
                name = _at(c[part][cat], i, None)
                if name:
                    lv[name] = _int(x)
        out.append(lv)
    return out[0], out[1]


def _cards_preset(d: dict, c: dict, k: int, base: dict) -> dict:
    ids = _list(d, "SlotPresetCardInt")
    on = _list(d, "SlotPresetCardAssignedBool")
    width = len(ids) // 5 if len(ids) >= 5 else len(ids)
    active = {_int(ids[i]) for i in range(k * width, min((k + 1) * width, len(ids))) if _at(on, i, False)}
    out = {}
    for i, name in enumerate(c["cards"]):
        if name and name in base:
            out[name] = {**base[name], "active": base[name]["level"] > 0 and i in active}
    return out


def _bots_preset(d: dict, c: dict, k: int) -> dict:
    out = {}
    for b in c["bots"]:
        presets = [p for p in _list(d, b["presets_key"]) if isinstance(p, dict)]
        if not presets:
            continue
        lv = [max(_int(_at(p.get("Levels") or [], j, 0)) for p in presets) for j in range(4)]
        plus = max(_int(p.get("PlusLevel")) for p in presets)
        p = _at(presets, k, {}) or {}
        display = [lv[3], lv[2], lv[0], lv[1]]      # save order -> display order
        e: dict[str, Any] = {"unlocked": bool(p.get("Unlocked")), "synced": False}
        if e["unlocked"]:
            e.update({st: display[j] for j, st in enumerate(b["stats"])})
            if b.get("plus") and any(q.get("PlusUnlocked") for q in presets):
                e[b["plus"]] = plus
        out[b["name"]] = e
    return out


def _guardians_preset(d: dict, c: dict, k: int) -> dict:
    owned = _list(d, "GuardianChipUnlocked")
    presets = [p for p in _list(d, "GuardianPresets") if isinstance(p, dict)]
    p = _at(presets, k, {}) or {}
    on = {_int(x) for x in (p.get("ChipSlot") or []) if _int(x, -1) >= 0}
    levels = [_list(d, "GuardianChipLevel")] + [q.get("ChipLevel") or [] for q in presets]
    out = {}
    for slot, g in enumerate(c["guardians"]):
        if not g.get("in_paths"):
            continue
        e: dict[str, Any] = {"unlocked": bool(_at(owned, slot, False)) and slot in on}
        if e["unlocked"]:
            e.update({st: max(_int(_at(arr, slot * 3 + j)) for arr in levels) for j, st in enumerate(g["stats"])})
        out[g["name"]] = e
    return out


def _modules_preset(d: dict, c: dict, k: int, base: dict) -> dict:
    items = {}
    for it in _list(d, "ModuleInventory") + _list(d, "ModuleEquipped"):
        if isinstance(it, dict) and it.get("Guid"):
            items[it["Guid"]] = it
    presets = [p for p in _list(d, "ModulePresets") if isinstance(p, dict)]
    p = _at(presets, k, {}) or {}
    guids = p.get("PrimaryModuleGuids") or []
    slot_levels = _list(d, "SlotLevels")
    out = {}
    for i, slot in enumerate(c["module_slots"]):
        m = dict(base.get(slot) or {})
        it = items.get(_at(guids, i, None))
        if it:
            sl = _at(slot_levels, i, None)
            m.update(_module(it, _int(sl) if isinstance(sl, (int, float)) and sl > 0 else None, c) or {})
        out[slot] = m
    return out


def _profiles(d: dict, c: dict, cards: dict, modules: dict) -> list[dict]:
    """Distinct global presets (same preset indices -> listed once, first name)."""
    out, seen = [], set()
    for k, g in enumerate(_list(d, "GlobalPresets")):
        if not isinstance(g, dict):
            continue
        idx = tuple(_int(g.get(f)) for f in ("WorkshopIndex", "CardsIndex", "BotsIndex", "ModulesIndex", "GuardiansIndex"))
        if idx in seen:
            continue
        ws, wsp = _ws_preset(d, c, idx[0])
        if not any(ws.values()):
            continue
        seen.add(idx)
        out.append({"index": k, "name": str(g.get("PresetName") or f"Preset {k + 1}"),
                    "workshop": ws, "workshop_plus": wsp,
                    "cards": _cards_preset(d, c, idx[1], cards),
                    "bots": _bots_preset(d, c, idx[2]),
                    "modules": _modules_preset(d, c, idx[3], modules),
                    "guardians": _guardians_preset(d, c, idx[4])})
    return out


def _workshop(d: dict, c: dict) -> tuple[dict, dict]:
    ws, wsp = {}, {}
    for cat, key in (("attack", "UpgradeWorkshopLevel"), ("defense", "UpgradeWorkshopDefenseLevel"),
                     ("utility", "UpgradeWorkshopUtilityLevel")):
        for i, lv in enumerate(_owned_levels(d, key)):
            name = _at(c["workshop"][cat], i, None)
            if name:
                ws[name] = lv
    for cat, key in (("attack", "EnhancementLevel"), ("defense", "EnhancementDefenseLevel"),
                     ("utility", "EnhancementUtilityLevel")):
        for i, lv in enumerate(_owned_levels(d, key)):
            name = _at(c["workshop_plus"][cat], i, None)
            if name:
                wsp[name] = lv
    return ws, wsp


def _uws(d: dict, c: dict) -> tuple[dict, dict]:
    lv = _list(d, "UltimateWeaponLevel")
    unl = _list(d, "UltimateWeaponUnlocked")
    plv = _list(d, "UltimateWeaponPlusLevel")
    punl = _list(d, "UltimateWeaponPlusUnlocked")
    uws, plus = {}, {}
    for slot, u in enumerate(c["uws"]):
        unlocked = bool(_at(unl, slot, False))
        e: dict[str, Any] = {"unlocked": unlocked}
        if unlocked:
            for k, stat in enumerate(u["stats"]):
                e[stat] = _int(_at(lv, slot * 3 + k))
        uws[u["name"]] = e
        if _at(punl, slot, False):
            plus[u["name"]] = {"unlocked": True, u["plus"]: _int(_at(plv, slot))}
        else:
            plus[u["name"]] = {"unlocked": False}
    return uws, plus


def _cards(d: dict, c: dict) -> dict:
    lv = _list(d, "CardLevel")
    unl = _list(d, "CardUnlocked")
    act = _list(d, "CardActive")
    mast = _list(d, "CardMasteryUnlocked")
    out = {}
    for i, name in enumerate(c["cards"]):
        if not name:
            continue
        owned = bool(_at(unl, i, False))
        out[name] = {"level": max(1, _int(_at(lv, i, 1))) if owned else 0,
                     "active": owned and bool(_at(act, i, False)),
                     "mastery_unlocked": bool(_at(mast, i, False))}
    return out


def _module(item: dict | None, level: int | None, c: dict) -> dict | None:
    if not isinstance(item, dict):
        return None
    info = c["module_info"].get(str(_int(item.get("InfoIndex"), -1)))
    rar = _int(item.get("CurrentRarity"))
    rarities = c["module_rarities"]
    subs = []
    for eid in item.get("Effects") or []:
        e = c["module_effects"].get(str(_int(eid)))
        if _int(eid) > 0 and e and e.get("name"):
            subs.append({"name": e["name"], "rarity": e["rarity"]})
    return {
        "name": info["name"] if info and info.get("unique") and info.get("name") else "",
        "module": info.get("name") if info else None,
        "rarity": rarities[rar - 1] if 1 <= rar <= len(rarities) else "",
        "level": level if level is not None else _int(item.get("Level")),
        "substats": subs,
    }


def _modules(d: dict, c: dict) -> dict:
    eq = _list(d, "ModuleEquipped")
    slot_levels = _list(d, "SlotLevels")
    assists = _list(d, "AssistModuleSlots")
    out = {}
    for i, slot in enumerate(c["module_slots"]):
        sl = _at(slot_levels, i, None)
        m = _module(_at(eq, i, None), _int(sl) if isinstance(sl, (int, float)) and sl > 0 else None, c) or {
            "name": "", "rarity": "", "level": 0, "substats": []}
        a = _at(assists, i, None)
        a = a if isinstance(a, dict) else {}
        m["assist_unlocked"] = bool(a.get("Unlocked"))
        alv = _int(a.get("Level"))
        m["assist"] = _module(a.get("EquippedModule"), alv if alv > 0 else None, c) if m["assist_unlocked"] else None
        m["assist_bonus_level"] = _int(a.get("MainEffectEfficiencyLevel"))
        m["assist_substat_level"] = _int(a.get("SubstatEfficiencyLevel"))
        out[slot] = m
    return out


def _bots(d: dict, c: dict) -> dict:
    out = {}
    cur = _int(d.get("CurrentBotPreset"))
    for b in c["bots"]:
        presets = [p for p in _list(d, b["presets_key"]) if isinstance(p, dict)]
        if not presets:
            continue
        # the current preset, or the one where the bot is actually unlocked
        p = _at(presets, cur, None)
        if not (isinstance(p, dict) and p.get("Unlocked")):
            p = next((q for q in presets if q.get("Unlocked")), presets[0])
        lv = [_int(x) for x in (p.get("Levels") or [])] + [0, 0, 0, 0]
        display = [lv[3], lv[2], lv[0], lv[1]]      # save order -> display order
        e: dict[str, Any] = {"unlocked": bool(p.get("Unlocked")), "synced": False}
        if e["unlocked"]:
            e.update({st: display[k] for k, st in enumerate(b["stats"])})
            if b.get("plus") and p.get("PlusUnlocked"):
                e[b["plus"]] = _int(p.get("PlusLevel"))
        out[b["name"]] = e
    return out


def _guardians(d: dict, c: dict) -> dict:
    lv = _list(d, "GuardianChipLevel")
    unl = _list(d, "GuardianChipUnlocked")
    out = {}
    for slot, g in enumerate(c["guardians"]):
        if not g.get("in_paths"):
            continue
        e: dict[str, Any] = {"unlocked": bool(_at(unl, slot, False))}
        if e["unlocked"]:
            e.update({st: _int(_at(lv, slot * 3 + k)) for k, st in enumerate(g["stats"])})
        out[g["name"]] = e
    return out


def _relics(d: dict, c: dict) -> dict[str, float]:
    owned = {i for i, v in enumerate(_list(d, "RelicsUnlocked"))
             if (v is True) or (not isinstance(v, bool) and _int(v) >= 1)}
    owned |= {_int(i) for i in _list(d, "ProfileRelics") if _int(i, -1) >= 0}
    out: dict[str, float] = {}
    for i in owned:
        r = _at(c["relics"], i, None)
        if r and r.get("bonus_type") and r.get("value") is not None:
            out[r["bonus_type"]] = round(out.get(r["bonus_type"], 0.0) + r["value"], 6)
    return out


def _themes(d: dict, c: dict) -> float:
    bonus = 1.0
    for key, per in c["themes_bonus_per_item"].items():
        flags = _list(d, key)
        bonus += per * sum(1 for i, f in enumerate(flags) if f is True and i > 0)  # index 0 = default
    return round(bonus, 4)


def _vault(d: dict, c: dict) -> dict[str, int]:
    v = d.get("Vault") if isinstance(d.get("Vault"), dict) else {}
    ups = v.get("UpgradesLevel") or {}
    pairs = ups.items() if isinstance(ups, dict) else (
        (x.get("Key"), x.get("Value")) for x in ups if isinstance(x, dict))
    out = {}
    for vid, lv in pairs:
        t = c["vault"].get(str(vid))
        if t and _int(lv) > 0:
            out[t["name"]] = min(_int(lv), t["max_level"])
    return out


def _player(d: dict) -> dict:
    pbs = _list(d, "HighestWaveThisTier")          # index = tier (index 0 unused)
    tier_pbs = {str(t): _int(w) for t, w in enumerate(pbs) if t > 0 and _int(w) > 0}
    tier = max((int(t) for t in tier_pbs), default=1)
    cur = _int(d.get("CurrentTier"))
    farming = cur if str(cur) in tier_pbs else tier
    disso = {}
    for k, field in DISSONANCE_FIELDS.items():
        arr = _list(d, field)
        disso[k] = [float(_at(arr, t, 0) or 0) for t in range(1, 25)]
    return {"tier": tier, "farming_tier": farming, "wave": tier_pbs.get(str(farming), 0),
            "tier_pbs": tier_pbs, "dissonant_pbs": disso,
            "currency": {k: _int(d.get(f)) for k, f in
                         (("stones", "Stones"), ("medals", "Medals"), ("bits", "Bits"), ("gems", "Gems"))
                         if isinstance(d.get(f), (int, float))}}


def _coins_per_hour(d: dict, farming_tier: int) -> float | None:
    """Coins per real hour over the BattleHistory runs (not tournaments, at least
    an hour long) at the farming tier; any tier when none is there."""
    runs = [b for b in _list(d, "BattleHistory") if isinstance(b, dict) and not b.get("IsTournament")
            and isinstance(b.get("RealTime"), (int, float)) and b["RealTime"] >= 3600
            and isinstance(b.get("CoinsEarned"), (int, float))]
    pick = [b for b in runs if _int(b.get("Tier")) == farming_tier] or runs
    secs = sum(b["RealTime"] for b in pick)
    if pick and secs > 0:
        return sum(b["CoinsEarned"] for b in pick) / secs * 3600
    # no usable history: the run in progress, if it has lasted 10 minutes
    rt, ce = d.get("RealTimeThisRound"), d.get("CoinsEarnedThisRound")
    if isinstance(rt, (int, float)) and isinstance(ce, (int, float)) and rt >= 600 and ce > 0:
        return ce / rt * 3600
    return None


def _lab_speedup(d: dict) -> float | None:
    speeds = [float(s) for s in _list(d, "LabSpeedUpSpeed") if isinstance(s, (int, float)) and s >= 1]
    if not speeds:
        return None
    return Counter(speeds).most_common(1)[0][0]


def parse_tool_export(obj: dict) -> PlayerState:
    c = catalog()
    ws, wsp = _workshop(obj, c)
    uws, uw_plus = _uws(obj, c)
    settings = Settings()
    sp = _lab_speedup(obj)
    if sp:
        settings.lab_speedup = sp
    player = _player(obj)
    cards, modules = _cards(obj, c), _modules(obj, c)
    player["profiles"] = _profiles(obj, c, cards, modules)
    player["profile_current"] = _int(obj.get("CurrentGlobalPreset"))
    cph = _coins_per_hour(obj, player["farming_tier"])
    if cph and cph > 0:
        settings.coin_per_hour = round(cph)
    # eRegen!AR21 "Wall Health": on when the player owns the wall (Wall Health WS bought)
    settings.extra["regen_include_wall"] = ws.get("Wall Health", 0) > 0
    p = {
        "labs": _labs(obj, c),
        "workshop": ws,
        "workshop_plus": wsp,
        "uws": uws,
        "uw_plus": uw_plus,
        "cards": cards,
        "modules": modules,
        "relics": _relics(obj, c),
        "themes": {"TS Coin Bonus": _themes(obj, c)},
        "vault": _vault(obj, c),
        "bots": _bots(obj, c),
        "guardians": _guardians(obj, c),
        "player": player,
        "settings": settings.__dict__,
    }
    return PlayerState.from_dict(p)
