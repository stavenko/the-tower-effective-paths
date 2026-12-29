from __future__ import annotations

import json
import time

from .calculators import build_calculators
from .engine import run_path
from .paths import TABS, all_models
from .player import PlayerState
from .player_schema import normalize
from .profile import build_profile


RESULT_VERSION = 5   # bump when stored results must be recomputed on load


COST_MODES = ("D+FT", "Max(D,FT)", "DO", "FTO")
VARIANT_STEPS = 100      # every variant is computed this deep; the page shows the first N


def variant_dims(model, presets: tuple = ()) -> dict:
    """Settings a path depends on that the page switches without a recompute."""
    d = {"ws_preset": presets} if presets else {}
    if model.unit == "days":
        d["cost_mode"] = COST_MODES
    if model.id == "hp.regen":
        d["regen_include_wall"] = (False, True)
    elif model.tab == "hp":
        d["hp_include_wall"] = (False, True)
    return d


def _combos(dims: dict) -> list[dict]:
    out = [{}]
    for k, vals in dims.items():
        out = [{**o, k: v} for o in out for v in vals]
    return out


def compute_all(player: PlayerState) -> dict:
    t0 = time.perf_counter()
    normalize(player)               # canonical keys for every path (idempotent)
    base = player.to_dict()
    copies: dict[tuple, PlayerState] = {}
    ws_presets = (player.player or {}).get("ws_presets") or []
    presets_by_index = {pr["index"]: pr for pr in ws_presets}
    preset_ids = tuple(presets_by_index)

    def player_for(var: dict) -> PlayerState:
        s = player.settings
        ex = s.extra or {}
        key = (var.get("ws_preset"), var.get("cost_mode", s.cost_mode),
               bool(var.get("hp_include_wall", ex.get("hp_include_wall", False))),
               bool(var.get("regen_include_wall", ex.get("regen_include_wall", False))))
        if key not in copies:
            d = json.loads(json.dumps(base))
            if key[0] is not None:
                # the preset's in-run workshop levels; WS+ stays at the bought level:
                # a preset set below it costs nothing to raise, it is not a purchase
                d["workshop"] = dict(presets_by_index[key[0]]["workshop"])
            d["settings"]["cost_mode"] = key[1]
            d["settings"]["steps"] = VARIANT_STEPS
            d["settings"]["extra"] = {**(d["settings"].get("extra") or {}),
                                      "hp_include_wall": key[2], "regen_include_wall": key[3]}
            q = PlayerState.from_dict(d)
            normalize(q)
            copies[key] = q
        return copies[key]

    paths = []
    for model in all_models():
        for var in _combos(variant_dims(model, preset_ids)):
            try:
                r = run_path(model, player_for(var))
            except Exception as e:  # keep other paths working
                r = {"id": model.id, "tab": model.tab, "title": model.title,
                     "unit": model.unit, "error": f"{type(e).__name__}: {e}",
                     "steps": [], "upgrades": []}
            r["variant"] = var
            paths.append(r)
    return {
        "tabs": TABS,
        "profile": build_profile(player),
        "paths": paths,
        "calc": _safe(build_calculators, player),
        "settings": player.settings.__dict__,
        "variant_steps": VARIANT_STEPS,
        "ws_presets": [{"index": pr["index"], "name": pr["name"]} for pr in ws_presets],
        "ws_preset_current": (player.player or {}).get("ws_preset_current"),
        "version": RESULT_VERSION,
        "compute_ms": round((time.perf_counter() - t0) * 1000, 1),
    }


def _safe(fn, player):
    try:
        return fn(player)
    except Exception as e:  # a broken calculator must not break the page
        return {"error": f"{type(e).__name__}: {e}"}
