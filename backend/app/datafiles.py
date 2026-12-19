"""Load bundled JSON data files.

Locally the files are read from <repo>/data/<rel>. In the Cloudflare Worker
(which bundles only .py files) tools/build_worker.py embeds them into the
generated package `gamedata` as Python modules; this loader prefers those.
"""
from __future__ import annotations

import importlib
import json
from functools import lru_cache
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


@lru_cache(maxsize=None)
def load_json(rel: str):
    """rel: path under data/, e.g. "game/DVT_Laboratory.json"."""
    try:
        index = importlib.import_module("gamedata").FILES
    except ImportError:
        index = None
    if index is not None and rel in index:
        mod = importlib.import_module(f"gamedata.{index[rel]}")
        return json.loads(mod.DATA)
    return json.loads((ROOT / "data" / rel).read_text())
