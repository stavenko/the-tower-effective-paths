"""Player profile: the current state of every upgrade, derived from levels.

For each upgrade: current level, max level, current effect value (where the
game tables have it), cost/duration of the next level (with the player's
discounts), and totals (discounts, relic bonuses, ...).

Input is a normalized PlayerState (canonical schema of app/player.py). Game data comes from
data/sources/*.json (IDS source sheets).
"""
from __future__ import annotations

import json
from functools import lru_cache
from pathlib import Path

from .player import PlayerState

SRC = Path(__file__).resolve().parents[2] / "data" / "sources"


@lru_cache(maxsize=None)
def src(path: str) -> dict:
    from .datafiles import load_json
    return load_json(f"sources/{path}")


def _at(lst, i):
    return lst[i] if lst is not None and 0 <= i < len(lst) else None


# ------------------------------------------------------------------ totals

def lab_coin_discount(p: PlayerState) -> float:
    """Labs Coin Discount: 0.3% per level."""
    return 0.003 * p.labs.get("Labs Coin Discount", 0)


def lab_speed_multiplier(p: PlayerState) -> float:
    """Labs Speed: +2% per level, times the Lab Speed relic bonus."""
    relic = p.relics.get("Lab Speed", 0.0)
    return (1 + 0.02 * p.labs.get("Labs Speed", 0)) * (1 + relic)


def relic_totals(p: PlayerState) -> dict[str, float]:
    """Sum of owned relic bonuses by bonus type (canonical p.relics; owned
    relic names are resolved to bonus totals by player_schema.normalize)."""
    return {k: float(v or 0) for k, v in p.relics.items()}


# ------------------------------------------------------------------ sections

def labs_section(p: PlayerState) -> list[dict]:
    meta = src("laboratory/labs.json")["labs"]
    levels = src("laboratory/lab_levels.json")["labs"]
    disc = lab_coin_discount(p)
    speed = lab_speed_multiplier(p) * max(p.settings.lab_speedup, 1.0)
    rows = []
    for name, m in meta.items():
        lvl = int(p.labs.get(name, 0))
        tbl = levels.get(name, {})
        cost = _at(tbl.get("cost"), lvl)           # index i -> level i+1
        dur = _at(tbl.get("duration_s"), lvl)
        maxed = m.get("max_level") is not None and lvl >= m["max_level"]
        rows.append({
            "name": name, "category": m.get("category"), "level": lvl,
            "max_level": m.get("max_level"), "target": p.lab_targets.get(name),
            "unlock_tier": m.get("unlock_tier"), "unlock_wave": m.get("unlock_wave"),
            "next_cost": None if maxed or cost is None else cost * (1 - disc),
            "next_duration_s": None if maxed or dur is None else dur / speed,
            "tier_list": m.get("tier_list_rank") or m.get("tier_list_tier"),
            "maxed": maxed,
        })
    return rows


GROUPS = (("attack", "Атака"), ("defense", "Защита"), ("utility", "Утилиты"))


def _catalog_groups(key: str) -> list[tuple[str, str]]:
    """[(group title, name)] in game order, from the game export catalog."""
    cat = src("game_export/export_catalog.json")[key]
    return [(title, n) for gid, title in GROUPS for n in cat.get(gid, []) if n]


def workshop_section(p: PlayerState) -> list[dict]:
    # ws_max_levels rows follow game order, but sub-stats carry the sheet's
    # "Unlock X (N ¢)" labels, so names come from the catalog by position.
    maxes = [r["max_level"] for r in src("workshop/ws_max_levels.json")["workshop"]]
    vals = src("workshop/ws_values.json")["values"]
    rows = []
    for (grp, name), mx in zip(_catalog_groups("workshop"), maxes):
        lvl = int(p.workshop.get(name, 0))
        rows.append({"grp": grp, "name": name, "level": lvl, "max_level": mx,
                     "value": _at(vals.get(name), lvl), "maxed": lvl >= mx})
    return rows


def workshop_plus_section(p: PlayerState) -> list[dict]:
    costs = src("workshop/ws_plus_costs.json")["costs"]
    grp_of = {n: g for g, n in _catalog_groups("workshop_plus")}
    rows = []
    for name, lst in costs.items():
        lvl = int(p.workshop_plus.get(name, 0))
        nxt = _at(lst, lvl + 1)
        rows.append({"grp": grp_of.get(name, "Утилиты"), "name": name, "level": lvl,
                     "max_level": len(lst) - 1, "next_cost": nxt, "maxed": nxt is None,
                     "invested": sum(x for x in lst[1:lvl + 1] if isinstance(x, (int, float)))})
    return rows


RELIC_ATTACK = {"Damage", "Attack Speed", "Crit Chance", "Crit Factor", "Damage / Meter",
                "Super Critical Chance", "Super Critical Mult", "Rend Armor Mult",
                "Ultimate Damage", "Free Attack Upgrade", "Bot Range"}
RELIC_DEFENSE = {"Health", "Health Regen", "Defense Absolute", "Defense %", "Thorns",
                 "Knockback Force", "Orb Speed", "Wall Rebuild", "Free Defense Upgrade"}


def relics_section(p: PlayerState) -> list[dict]:
    def grp(k):
        return "Атака" if k in RELIC_ATTACK else "Защита" if k in RELIC_DEFENSE else "Утилиты"
    order = {t: i for i, (_, t) in enumerate(GROUPS)}
    rows = [{"grp": grp(k), "name": k, "value": v} for k, v in relic_totals(p).items() if v]
    return sorted(rows, key=lambda r: (order[r["grp"]], -r["value"]))


def _leveled_groups(groups: dict, state: dict, unit: str) -> list[dict]:
    rows = []
    for group, stats in groups.items():
        st = state.get(group, {}) or {}
        for stat, t in stats.items():
            if not isinstance(t, dict) or "value" not in t:
                continue
            first = t.get("first_level", 0)
            lvl = int(st.get(stat, first))
            i = lvl - first
            nxt_cost = _at(t.get("cost"), i + 1)
            rows.append({
                "group": group, "name": stat, "level": lvl, "max_level": t.get("max_level"),
                "value": _at(t["value"], i), "next_value": _at(t["value"], i + 1),
                "next_cost": nxt_cost, "unit": unit, "maxed": nxt_cost is None,
                "unlocked": bool(st.get("unlocked", st != {})),
            })
    return rows


def uws_section(p: PlayerState) -> list[dict]:
    groups = src("uws/uw_upgrades.json")["groups"]
    state = {**p.uws, **{f"{k} +": v for k, v in p.uw_plus.items()}}
    return _leveled_groups(groups, state, "stones")


def bots_section(p: PlayerState) -> list[dict]:
    return _leveled_groups(src("bots/bot_upgrades.json")["groups"], p.bots, "medals")


def guardians_section(p: PlayerState) -> list[dict]:
    return _leveled_groups(src("guardians/guardian_upgrades.json")["groups"], p.guardians, "bits")


def cards_section(p: PlayerState) -> list[dict]:
    rows = []
    for c in src("cards/cards.json")["cards"]:
        st = p.cards.get(c["card"], {}) or {}
        lvl = int(st.get("level", 0))
        mastery = int(p.labs.get(f"{c['card']} Mastery", 0))
        rows.append({
            "name": c["card"], "level": lvl, "max_level": 7,
            "value": c["values_by_level"].get(str(lvl)) if lvl else None,
            "active": bool(st.get("active", False)),
            "mastery": c.get("mastery"), "mastery_level": mastery,
            "mastery_unlocked": bool(st.get("mastery_unlocked", False)),
            "mastery_value": (c.get("mastery_per_level") or 0) * mastery if mastery else 0,
            "mastery_unlock_stones": c.get("mastery_stone_cost"),
            "maxed": lvl >= 7,
        })
    return rows


def vault_section(p: PlayerState) -> list[dict]:
    rows = []
    for u in src("vault/vault_upgrades.json")["upgrades"]:
        name = u["upgrade"]
        lvl = int(p.vault.get(name, 0))
        base = 1 if name == "Ad Gem Stack" else 0
        costs = u.get("costs") or []
        rows.append({
            "name": name, "tree": u.get("tree"), "section": u.get("section"),
            "level": lvl, "max_level": u.get("max_level"),
            "value": base + lvl * (u.get("per_level") or 0),
            "next_cost": _at(costs, lvl), "unit": "keys",
            "maxed": u.get("max_level") is not None and lvl >= u["max_level"],
        })
    return rows


def modules_section(p: PlayerState) -> list[dict]:
    base = {r["rarity"]: r for r in src("modules/module_base_stats.json")["rows"]}
    costs = {r["level"]: r for r in src("modules/module_level_costs.json")["rows"]}
    subs = {r["substat"]: r for r in src("modules/module_substats.json")["rows"]}
    rows = []
    for slot in ("cannon", "armor", "generator", "core"):
        m = p.modules.get(slot)
        if not m:
            continue
        lvl = int(m.get("level", 0))
        rarity = m.get("rarity")
        per = (base.get(rarity) or {}).get(slot.capitalize())
        nxt = costs.get(lvl + 1)
        rows.append({
            "slot": slot, "name": m.get("name"), "rarity": rarity, "level": lvl,
            "main_stat_per_level": per,
            "next_cost": {"shards": nxt["shards"], "coins": nxt["coins"]} if nxt else None,
            "substats": [{**s, "value": (subs.get(s.get("name")) or {}).get(s.get("rarity"))}
                         for s in m.get("substats", [])],
            "assist": m.get("assist"),
            "assist_rarity_cap": m.get("assist_rarity_cap"),
            "assist_bonus_level": m.get("assist_bonus_level", 0),
            "assist_substat_level": m.get("assist_substat_level", 0),
        })
    return rows


SECTIONS = [
    ("labs", "Лаборатория", labs_section),
    ("workshop", "Workshop", workshop_section),
    ("workshop_plus", "Workshop+", workshop_plus_section),
    ("uws", "Ультимативное оружие", uws_section),
    ("cards", "Карты", cards_section),
    ("modules", "Модули", modules_section),
    ("vault", "Vault", vault_section),
    ("bots", "Боты", bots_section),
    ("guardians", "Стражи", guardians_section),
    ("relics", "Реликвии", relics_section),
]


def build_profile(p: PlayerState) -> dict:
    out = {"sections": [], "totals": {
        "lab_coin_discount": lab_coin_discount(p),
        "lab_speed_multiplier": lab_speed_multiplier(p),
        "relics": relic_totals(p),
    }}
    for sid, title, fn in SECTIONS:
        try:
            rows = fn(p)
            out["sections"].append({"id": sid, "title": title, "rows": rows})
        except Exception as e:  # a broken table must not break the page
            out["sections"].append({"id": sid, "title": title, "rows": [],
                                    "error": f"{type(e).__name__}: {e}"})
    return out
