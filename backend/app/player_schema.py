"""Normalization of a PlayerState to the canonical schema of app/player.py.

`normalize(p)` accepts the alternate / legacy spellings that parsers, old
player files and the first versions of the path modules used, rewrites them
to the canonical keys and fills defaults. It is idempotent and cheap; it is
called by PlayerState.from_dict and once more by compute.compute_all, so the
path modules and the profile read canonical keys only.
"""
from __future__ import annotations

import json
import re
from functools import lru_cache
from pathlib import Path
from typing import Any

from .player import PlayerState

ROOT = Path(__file__).resolve().parents[2]

DISSONANCE_KEYS = ("Attack", "Defense", "Utility", "Ultimate Weapon")
_DISSO_ALIASES = {"attack": "Attack", "defense": "Defense", "defence": "Defense",
                  "utility": "Utility", "ultimate weapon": "Ultimate Weapon",
                  "ultimate weapons": "Ultimate Weapon", "uw": "Ultimate Weapon",
                  "ultimate": "Ultimate Weapon"}
MODULE_SLOTS = ("cannon", "armor", "generator", "core")
_CARD_ALIASES = {"Recovery Package": "Recovery Package Chance"}
_WS_ALIASES = {"Recovery Package Chance": "Package Chance", "Max Amount": "Max Recovery"}
_PERK_RESERVED = ("enabled", "active", "selected")
DEFAULT_ASSIST_RARITY_CAP = "Epic"     # _IDS!BG3/BL3/BQ3/BV3 default


# ------------------------------------------------------------------ game tables

@lru_cache(maxsize=None)
def _lab_ci() -> dict[str, str]:
    from . import game_data as gd
    return {n.lower(): n for n in gd.lab_names()}


@lru_cache(maxsize=None)
def _uw_plus_stats() -> dict[str, set]:
    """UW -> UW+ stat names (uws/uw_upgrades.json groups "<UW> +")."""
    f = ROOT / "data" / "sources" / "uws" / "uw_upgrades.json"
    out: dict[str, set] = {}
    try:
        groups = json.loads(f.read_text())["groups"]
    except (OSError, ValueError, KeyError):
        return out
    for g, stats in groups.items():
        if g.endswith(" +"):
            out[g[:-2]] = set(stats)
    return out


@lru_cache(maxsize=None)
def _relic_rows() -> dict[str, dict]:
    f = ROOT / "data" / "sources" / "themes_songs_relics" / "relics.json"
    try:
        return {r["relic"]: r for r in json.loads(f.read_text())["rows"]}
    except (OSError, ValueError, KeyError):
        return {}


# ------------------------------------------------------------------ scalars

def truthy(v) -> bool:
    if isinstance(v, str):
        return v.strip().lower() in ("1", "true", "yes", "y", "on", "✅")
    return bool(v)


def _num(v, default=0.0) -> float:
    if isinstance(v, bool):
        return float(v)
    if isinstance(v, (int, float)):
        return float(v)
    if isinstance(v, str):
        s = v.strip().lstrip("xX").replace(",", "")
        try:
            return float(s)
        except ValueError:
            return default
    return default


def level(v) -> int | None:
    """A level: number, numeric string, or the sheet's "05 | ..." display text
    (LEFT(..., 2)). "Locked" / "" / None -> None."""
    if isinstance(v, bool):
        return int(v)
    if isinstance(v, (int, float)):
        return int(v)
    if isinstance(v, str):
        m = re.match(r"\s*(-?\d+)", v)
        return int(m.group(1)) if m else None
    return None


def _tier_key(k) -> int | None:
    d = re.sub(r"\D", "", str(k))
    return int(d) if d else None


def pb_list(v) -> list[float]:
    """24 PBs (T1..T24) from a list or a {tier: wave} dict ("1", 1, "T1", "Tier 1")."""
    out = [0.0] * 24
    if isinstance(v, dict):
        for k, w in v.items():
            t = _tier_key(k)
            if t and 1 <= t <= 24:
                out[t - 1] = _num(w)
    elif isinstance(v, (list, tuple)):
        for i, w in enumerate(list(v)[:24]):
            out[i] = _num(w)
    return out


# ------------------------------------------------------------------ sections

def _labs(d: dict) -> dict:
    ci = _lab_ci()
    out: dict[str, int] = {}
    for k, v in (d or {}).items():
        name = ci.get(str(k).strip().lower(), str(k).strip())
        lv = level(v)
        out[name] = max(out.get(name, 0), lv or 0)
    return out


def _cards(p: PlayerState) -> None:
    out = {}
    for k, c in (p.cards or {}).items():
        name = str(k).strip()
        if name.endswith(" Card"):
            name = name[:-5]
        name = _CARD_ALIASES.get(name, name)
        c = dict(c or {}) if isinstance(c, dict) else {"level": c}
        lv = level(c.get("level"))
        m = c.pop("mastery", None)
        if "mastery_unlocked" not in c:
            c["mastery_unlocked"] = truthy(m) if isinstance(m, (bool, str)) else _num(m) > 0
        c["mastery_unlocked"] = truthy(c["mastery_unlocked"])
        # a numeric mastery is the mastery level = lab "<card> Mastery"
        if isinstance(m, (int, float)) and not isinstance(m, bool):
            p.labs.setdefault(f"{name} Mastery", int(m))
        c["level"] = lv if lv and lv > 0 else 1
        c["active"] = truthy(c.get("active", False))
        out[name] = c
    p.cards = out


def _modules(p: PlayerState) -> None:
    out = {}
    for k, m in (p.modules or {}).items():
        slot = str(k).strip().lower()
        if not isinstance(m, dict):
            continue
        m = dict(m)
        a = m.get("assist")
        a = dict(a) if isinstance(a, dict) and a else None
        # stone upgrades of the assist slot: legacy spellings
        for canon, alts in (("assist_bonus_level", ("assist_bonus_stone",)),
                            ("assist_substat_level", ("assist_substat_stone",))):
            for alt in alts:
                if alt in m:
                    m.setdefault(canon, m.pop(alt))
        if a is not None:
            for canon, alt in (("assist_bonus_level", "bonus_level"),
                               ("assist_substat_level", "substat_level"),
                               ("assist_rarity_cap", "rarity_cap")):
                if alt in a:
                    v = a.pop(alt)
                    m.setdefault(canon, v)
            a["level"] = level(a.get("level")) or 0
            a["substats"] = [dict(s) for s in (a.get("substats") or []) if isinstance(s, dict)]
        unlocked = truthy(m.get("assist_unlocked", a is not None))
        m["assist_unlocked"] = unlocked and a is not None
        m["assist"] = a if m["assist_unlocked"] else None
        m["assist_bonus_level"] = level(m.get("assist_bonus_level")) or 0
        m["assist_substat_level"] = level(m.get("assist_substat_level")) or 0
        m["assist_rarity_cap"] = str(m.get("assist_rarity_cap") or DEFAULT_ASSIST_RARITY_CAP)
        m["level"] = level(m.get("level")) or 0
        m["name"] = str(m.get("name") or "")
        m["rarity"] = str(m.get("rarity") or "")
        m["substats"] = [dict(s) for s in (m.get("substats") or []) if isinstance(s, dict)]
        out[slot] = m
    p.modules = out


def _uws(p: PlayerState) -> None:
    plus_stats = _uw_plus_stats()
    uws, uwp = {}, {}
    for k, d in (p.uw_plus or {}).items():
        name = str(k).strip()
        if name.endswith(" +"):
            name = name[:-2]
        uwp[name] = dict(d) if isinstance(d, dict) else {"unlocked": d}
    for k, d in (p.uws or {}).items():
        name = str(k).strip()
        d = dict(d) if isinstance(d, dict) else {"unlocked": d}
        # UW targets kept inside the UW (first econ convention)
        t = d.pop("targets", None)
        if isinstance(t, dict):
            p.uw_targets.setdefault(name, {}).update(t)
        # UW+ stats given on the UW go to uw_plus
        for st in list(d):
            if st in plus_stats.get(name, ()):
                uwp.setdefault(name, {}).setdefault(st, d.pop(st))
        out = {}
        for st, v in d.items():
            if st == "unlocked":
                continue
            lv = level(v)
            if lv is not None:
                out[st] = lv
        out["unlocked"] = truthy(d["unlocked"]) if "unlocked" in d else bool(d)
        uws[name] = out
    for name, d in uwp.items():
        out = {}
        for st, v in d.items():
            if st == "unlocked":
                continue
            lv = level(v)
            if lv is not None and lv >= 0:
                out[st] = lv
        unlocked = truthy(d["unlocked"]) if "unlocked" in d else bool(out)
        if unlocked:
            for st in plus_stats.get(name, ()):
                out.setdefault(st, 0)
        else:
            out = {}
        out["unlocked"] = unlocked
        uwp[name] = out
    p.uws, p.uw_plus = uws, uwp


def _uw_targets(p: PlayerState) -> None:
    # damage convention: lab_targets["uw:<UW>:<stat>"]
    for k in [k for k in p.lab_targets if str(k).startswith("uw:")]:
        v = p.lab_targets.pop(k)
        parts = str(k).split(":", 2)
        if len(parts) == 3:
            p.uw_targets.setdefault(parts[1], {})[parts[2]] = v
    out = {}
    for uw, d in (p.uw_targets or {}).items():
        if not isinstance(d, dict):
            continue
        o = {}
        for st, v in d.items():
            if v in (None, ""):
                continue
            if isinstance(v, str) and v.strip().lower().startswith("lo"):
                o[st] = -1
            else:
                lv = level(v)
                if lv is not None:
                    o[st] = lv
        if o:
            out[str(uw).strip()] = o
    p.uw_targets = out


def _owned_groups(d: dict, flags=("unlocked",)) -> dict:
    out = {}
    for k, g in (d or {}).items():
        g = dict(g) if isinstance(g, dict) else {"unlocked": g}
        o = {}
        for st, v in g.items():
            if st in ("unlocked", "synced", "sync"):
                continue
            lv = level(v)
            if lv is not None:
                o[st] = lv
        o["unlocked"] = truthy(g["unlocked"]) if "unlocked" in g else bool(g)
        if "synced" in flags:
            o["synced"] = truthy(g.get("synced", g.get("sync", False)))
        out[str(k).strip()] = o
    return out


def _perks(d: Any) -> dict:
    d = d or {}
    if isinstance(d, (list, tuple, set)):
        d = {"active": list(d)}
    active: list[str] = []

    def add(n):
        if n not in active:
            active.append(n)
    for key in ("active", "selected"):
        v = d.get(key)
        if isinstance(v, (list, tuple, set)):
            for n in v:
                add(str(n))
    for k, v in d.items():
        if k not in _PERK_RESERVED and isinstance(v, (bool, str, int)) and truthy(v):
            add(str(k))
    return {"enabled": truthy(d.get("enabled", True)), "active": active}


def _relics(p: PlayerState) -> None:
    rows = _relic_rows()
    out: dict[str, float] = {}
    for k, v in (p.relics or {}).items():
        if k == "TS Coin Bonus":
            p.themes.setdefault(k, _num(v, 1.0))
            continue
        if k in rows:                       # owned relic name -> its bonus
            if truthy(v):
                r = rows[k]
                out[r["bonus_type"]] = out.get(r["bonus_type"], 0.0) + (r["value"] or 0.0)
        else:
            out[k] = out.get(k, 0.0) + _num(v)
    p.relics = out
    p.themes = {k: _num(v, 1.0) for k, v in (p.themes or {}).items()}
    p.themes.setdefault("TS Coin Bonus", 1.0)


def _player(p: PlayerState) -> None:
    pl = dict(p.player or {})
    tier = level(pl.get("tier"))
    pl["tier"] = tier if tier and tier > 0 else 1
    ft = pl.get("farming_tier")
    if isinstance(ft, str) and ft.strip().lower() in ("tourney", "tournament"):
        pl["farming_tier"] = "Tourney"
    else:
        ft = level(ft)
        pl["farming_tier"] = ft if ft and ft > 0 else pl["tier"]
    pl["coin_multiplier"] = _num(pl.get("coin_multiplier", 1), 1.0) or 1.0
    tp = pl.get("tier_pbs") or {}
    if isinstance(tp, (list, tuple)):
        tp = {i + 1: w for i, w in enumerate(tp)}
    pl["tier_pbs"] = {str(t): _num(w) for k, w in tp.items()
                      if (t := _tier_key(k)) and _num(w) > 0}
    dp = {}
    for src in ("dissonance_pbs", "dissonant_pbs"):   # canonical wins
        for k, v in (pl.pop(src, None) or {}).items():
            dp[_DISSO_ALIASES.get(str(k).strip().lower(), str(k))] = pb_list(v)
    pl["dissonant_pbs"] = {k: dp.get(k, [0.0] * 24) for k in DISSONANCE_KEYS}
    if pl.get("uws_unlocked") in (None, ""):
        pl["uws_unlocked"] = sum(1 for d in p.uws.values() if d.get("unlocked"))
    pl["uws_unlocked"] = level(pl["uws_unlocked"]) or 0
    if pl.get("uwp_unlocked") in (None, ""):
        pl["uwp_unlocked"] = sum(1 for d in p.uw_plus.values() if d.get("unlocked"))
    pl["uwp_unlocked"] = level(pl["uwp_unlocked"]) or 0
    if pl.get("rend_unlocked") in (None, ""):
        pl["rend_unlocked"] = (p.labs.get("Max Rend Armor Multiplier", 0) > 0
                               or p.workshop.get("Rend Armor Chance", 0) > 0)
    pl["rend_unlocked"] = truthy(pl["rend_unlocked"])
    p.player = pl


# ------------------------------------------------------------------ entry point

def normalize(p: PlayerState) -> PlayerState:
    """Rewrite `p` in place to the canonical schema and return it."""
    p.labs = _labs(p.labs)
    p.lab_targets = dict(p.lab_targets or {})
    p.uw_targets = dict(p.uw_targets or {})
    _uw_targets(p)
    p.lab_targets = {k: lv for k, v in _labs_raw_targets(p.lab_targets).items()
                     if (lv := level(v)) is not None}
    ws = {}
    for k, v in (p.workshop or {}).items():
        name = _WS_ALIASES.get(str(k).strip(), str(k).strip())
        ws[name] = max(ws.get(name, 0), level(v) or 0)
    p.workshop = ws
    wsp = {}
    for k, v in (p.workshop_plus or {}).items():
        name = str(k).strip()
        if name.endswith(" +"):
            name = name[:-2]
        wsp[name] = max(wsp.get(name, 0), level(v) or 0)
    p.workshop_plus = wsp
    _cards(p)
    _modules(p)
    _uws(p)
    _relics(p)
    p.vault = {str(k).strip(): level(v) or 0 for k, v in (p.vault or {}).items()}
    p.bots = _owned_groups(p.bots, ("unlocked", "synced"))
    p.guardians = _owned_groups(p.guardians)
    p.perks = _perks(p.perks)
    _player(p)
    p.settings.extra = dict(p.settings.extra or {})
    return p


def _labs_raw_targets(d: dict) -> dict:
    ci = _lab_ci()
    return {ci.get(str(k).strip().lower(), str(k).strip()): v for k, v in d.items()}
