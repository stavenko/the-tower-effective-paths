from __future__ import annotations

import time

from .engine import run_path
from .paths import TABS, all_models
from .player import PlayerState
from .player_schema import normalize
from .profile import build_profile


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
        "settings": player.settings.__dict__,
        "compute_ms": round((time.perf_counter() - t0) * 1000, 1),
    }
