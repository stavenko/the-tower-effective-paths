"""Generic greedy path engine (port of the EPP_* logic of the spreadsheet).

Each step every available candidate is evaluated with
    ROI = (objective(after) / objective(now) - 1) / cost_metric
and the candidate with the highest ROI is taken (leftmost on ties, like
EPP_MATRIX). Its level grows and everything is recomputed.
"""
from __future__ import annotations

import math
import time
from dataclasses import dataclass, field
from typing import Callable

from .player import PlayerState


@dataclass
class Cost:
    coins: float = 0.0
    seconds: float = 0.0   # base lab duration (before speed-up)
    stones: float = 0.0
    keys: float = 0.0


@dataclass
class Candidate:
    id: str
    name: str
    kind: str                     # lab | wsplus | card_mastery | module | uw | vault | bot | perk ...
    purpose: str                  # what it improves, shown to the user
    # next_step(player, levels) -> (levels_to_add, Cost) or None when unavailable
    next_step: Callable[[PlayerState, dict], tuple[int, Cost] | None]
    max_level: Callable[[PlayerState], int | None] = lambda p: None


@dataclass
class PathModel:
    id: str                       # e.g. "econ.time"
    tab: str                      # econ | hp | damage
    title: str                    # shown on the button
    unit: str                     # days | stones | keys | coins
    description: str
    candidates: list[Candidate]
    initial_levels: Callable[[PlayerState], dict]
    objective: Callable[[PlayerState, dict], float]
    objective_label: str = "eValue"
    # default "+N levels per upgrade" limit (spreadsheet default); None = unlimited
    level_cap: int | None = None
    # optional custom metric; default depends on unit
    metric: Callable[[PlayerState, Cost], float] | None = None
    # optional custom gain (default: new/old - 1)
    gain: Callable[[PlayerState, dict, dict, float, float], float] | None = None


def time_metric_days(p: PlayerState, c: Cost) -> float:
    s = p.settings
    d = c.seconds / max(s.lab_speedup, 1e-9) / 86400.0
    ft = c.coins / (max(s.coin_per_hour, 1e-9) * 23.0)
    mode = s.cost_mode
    if mode == "DO":
        return d
    if mode == "FTO":
        return ft
    if mode.startswith("Max"):
        return max(d, ft)
    return d + ft


def default_metric(model: PathModel, p: PlayerState, c: Cost) -> float:
    if model.metric:
        return model.metric(p, c)
    if model.unit == "days":
        return time_metric_days(p, c)
    if model.unit == "stones":
        return c.stones
    if model.unit == "keys":
        return c.keys
    if model.unit == "coins":
        return c.coins
    raise ValueError(model.unit)


def _norm(name: str) -> str:
    """'Damage / Meter +' and 'Damage/Meter' -> same key."""
    return "".join(ch for ch in name.lower().removesuffix("+") if ch.isalnum())


def _finite(x) -> bool:
    return isinstance(x, (int, float)) and math.isfinite(x)


def run_path(model: PathModel, player: PlayerState) -> dict:
    t0 = time.perf_counter()
    s = player.settings
    levels = dict(model.initial_levels(player))
    start_levels = dict(levels)
    base = model.objective(player, levels)
    added = {c.id: 0 for c in model.candidates}
    cap = s.max_levels_per_upgrade if s.max_levels_per_upgrade else (model.level_cap or 10**9)
    steps = []
    cum = Cost()
    cum_days = 0.0
    start_value = base
    bought = {_norm(k): v for k, v in ((player.player or {}).get("wsp_bought") or {}).items()}

    for _ in range(s.steps):
        best = None
        for c in model.candidates:
            if added[c.id] >= cap:
                continue
            try:
                st = c.next_step(player, levels)
            except (KeyError, IndexError, TypeError, ZeroDivisionError):
                st = None
            if not st:
                continue
            n, cost = st
            if c.kind == "wsplus" and bought and _norm(c.name) in bought \
                    and levels.get(c.id, 0) + n <= bought[_norm(c.name)]:
                continue          # already bought, only off in this profile: not a purchase
            metric = default_metric(model, player, cost)
            if not _finite(metric) or metric <= 0:
                continue
            new = dict(levels)
            new[c.id] = new.get(c.id, 0) + n
            try:
                val = model.objective(player, new)
            except (KeyError, IndexError, TypeError, ZeroDivisionError, ValueError):
                continue
            if not _finite(val) or not _finite(base) or base == 0:
                continue
            gain = model.gain(player, levels, new, base, val) if model.gain else val / base - 1
            roi = gain / metric
            if not _finite(roi):
                continue
            if best is None or roi > best[0]:      # strict > keeps leftmost on ties
                best = (roi, c, n, cost, val, gain, metric)
        # stop when nothing improves the objective any more (the sheet would keep
        # listing zero-gain rows; they are useless as advice)
        if best is None or best[0] <= 0:
            break
        roi, c, n, cost, val, gain, metric = best
        lvl_from = levels.get(c.id, 0)
        levels[c.id] = lvl_from + n
        added[c.id] += n
        cum.coins += cost.coins
        cum.seconds += cost.seconds
        cum.stones += cost.stones
        cum.keys += cost.keys
        cum_days += time_metric_days(player, cost) if model.unit == "days" else 0
        steps.append({
            "candidate": c.id, "name": c.name, "kind": c.kind, "purpose": c.purpose,
            "level_from": lvl_from, "level_to": lvl_from + n,
            "cost": cost.__dict__.copy(),
            "duration_s": cost.seconds / max(s.lab_speedup, 1e-9),
            "metric": metric, "roi": roi, "gain_pct": gain * 100,
            "value": val, "value_vs_start_pct": (val / start_value - 1) * 100,
            "cumulative": {**cum.__dict__, "days": cum_days},
        })
        base = val

    upgrades = []
    for c in model.candidates:
        try:
            st = c.next_step(player, start_levels)
        except (KeyError, IndexError, TypeError, ZeroDivisionError):
            st = None
        upgrades.append({
            "candidate": c.id, "name": c.name, "kind": c.kind, "purpose": c.purpose,
            "level": start_levels.get(c.id, 0),
            "max_level": c.max_level(player),
            "next_cost": st[1].__dict__.copy() if st else None,
            "available": bool(st),
        })

    return {
        "id": model.id, "tab": model.tab, "title": model.title, "unit": model.unit,
        "description": model.description, "objective_label": model.objective_label,
        "start_value": start_value, "steps": steps, "upgrades": upgrades,
        "compute_ms": round((time.perf_counter() - t0) * 1000, 1),
    }
