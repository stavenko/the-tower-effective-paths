"""Calculators shown under «Калькуляторы»: stones for UWs, medals for bots and
bot cooldown (medal upgrade + its lab). The backend sends the level tables
from the start level on; the page sums them for the targets the player picks.

Cooldown of a bot = DVT_Bot value at its Cooldown level minus 1 s per level of
the "<bot> - Cooldown" lab (eEcon!DO5: gb_cd - gb_cd_lab)."""
from __future__ import annotations

from .player import PlayerState
from .profile import lab_coin_discount, lab_speed_multiplier, src

BOT_COOLDOWN_LAB = {"Flame Bot": "Flame Bot - Cooldown", "Thunder Bot": "Thunder Bot - Cooldown",
                    "Golden Bot": "Gold Bot - Cooldown", "Amplify Bot": "Amp Bot - Cooldown",
                    "Bot Bot": "Bot Bot - Cooldown"}


def _num(x):
    return x if isinstance(x, (int, float)) else None


def _table(groups: dict, state: dict) -> list[dict]:
    """Rows {group, name, unlocked, level, max_level, levels:[{level, value, cost}]}
    where cost is the price of reaching that level from the one before."""
    out = []
    for group, stats in groups.items():
        st = state.get(group, {}) or {}
        unlocked = bool(st.get("unlocked", st != {}))
        for stat, t in stats.items():
            if not isinstance(t, dict) or "value" not in t:
                continue
            first = t.get("first_level", 0)
            vals, costs = t["value"], t.get("cost") or []
            lvl = int(st.get(stat, first) or first)
            levels = []
            for i, v in enumerate(vals):
                c = costs[i] if i < len(costs) else None
                if i > 0 and _num(c) is None:
                    break                     # "Max" marker: no further level
                levels.append({"level": first + i, "value": v, "cost": _num(c) or 0})
            out.append({"group": group, "name": stat, "unlocked": unlocked, "level": lvl,
                        "max_level": levels[-1]["level"] if levels else lvl, "levels": levels})
    return out


def bot_cooldowns(p: PlayerState) -> list[dict]:
    groups = src("bots/bot_upgrades.json")["groups"]
    labs = src("laboratory/lab_levels.json")["labs"]
    meta = src("laboratory/labs.json")["labs"]
    disc = lab_coin_discount(p)
    speed = lab_speed_multiplier(p) * max(p.settings.lab_speedup, 1.0)
    out = []
    for bot, lab in BOT_COOLDOWN_LAB.items():
        t = (groups.get(bot) or {}).get("Cooldown")
        if not t:
            continue
        medal = _table({bot: {"Cooldown": t}}, p.bots)[0]
        tbl = labs.get(lab, {})
        mx = meta.get(lab, {}).get("max_level") or len(tbl.get("cost", []))
        lab_levels = [{"level": 0, "reduce": 0, "cost": 0, "seconds": 0}]
        for i in range(mx):
            c, d = (tbl.get("cost") or [])[i:i + 1], (tbl.get("duration_s") or [])[i:i + 1]
            lab_levels.append({"level": i + 1, "reduce": i + 1,
                               "cost": (c[0] if c else 0) * (1 - disc),
                               "seconds": (d[0] if d else 0) / speed})
        out.append({"bot": bot, "unlocked": medal["unlocked"], "lab": lab,
                    "medal": medal, "lab_level": int(p.labs.get(lab, 0)), "lab_levels": lab_levels})
    return out


def _uw_state(p: PlayerState) -> dict:
    """UW+ groups ("Chain Lightning +") live in p.uw_plus under the base name."""
    st = dict(p.uws or {})
    for g in src("uws/uw_upgrades.json")["groups"]:
        if g.endswith(" +"):
            st[g] = (p.uw_plus or {}).get(g[:-2], {}) or {"unlocked": False}
    return st


def build_calculators(p: PlayerState) -> dict:
    cur = (p.player or {}).get("currency") or {}
    return {
        "currency": cur,
        "uws": _table(src("uws/uw_upgrades.json")["groups"], _uw_state(p)),
        "bots": _table(src("bots/bot_upgrades.json")["groups"], p.bots),
        "bot_cd": bot_cooldowns(p),
        # price of the N-th unlock (index = N), it depends on how many are open, not which
        "unlock": {
            "uws": {"base": [r["cost"] for r in src("uws/uw_unlock_costs.json")["uw"]],
                    "plus": [r["cost"] for r in src("uws/uw_unlock_costs.json")["uw_plus"]]},
            "bots": {"base": [r["cost"] for r in src("bots/bot_unlock_costs.json")["rows"]]},
        },
    }
