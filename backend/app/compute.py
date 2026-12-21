from __future__ import annotations

import time

from .calculators import build_calculators
from .engine import run_path
from .paths import TABS, all_models
from .player import PlayerState
from .player_schema import normalize
from .profile import build_profile


RESULT_VERSION = 2   # bump when stored results must be recomputed on load


def compute_all(player: PlayerState) -> dict:
    t0 = time.perf_counter()
    normalize(player)               # canonical keys for every path (idempotent)
    paths = []
    for model in all_models():
        try:
            paths.append(run_path(model, player))
        except Exception as e:  # keep other paths working
            paths.append({"id": model.id, "tab": model.tab, "title": model.title,
                          "unit": model.unit, "error": f"{type(e).__name__}: {e}",
                          "steps": [], "upgrades": []})
    return {
        "tabs": TABS,
        "profile": build_profile(player),
        "paths": paths,
        "calc": _safe(build_calculators, player),
        "settings": player.settings.__dict__,
        "version": RESULT_VERSION,
        "compute_ms": round((time.perf_counter() - t0) * 1000, 1),
    }


def _safe(fn, player):
    try:
        return fn(player)
    except Exception as e:  # a broken calculator must not break the page
        return {"error": f"{type(e).__name__}: {e}"}
