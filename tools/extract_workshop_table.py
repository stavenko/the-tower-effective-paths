"""Build data/sources/workshop/ws_game_table.json: the game's workshop table
(max level and value at every level of every workshop upgrade).

Usage:
    python tools/extract_workshop_table.py <TheTowerSDK checkout> [out.json]

Source: TheTowerSDK (https://github.com/TmRxJD/TheTowerSDK, MIT License,
Copyright (c) 2026 TmRxJD), src/data/workshop/table.json, the game's workshop
table. Only read; names are mapped to the export catalog names this app uses.
"""
from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
# export catalog name -> SDK table name, where they differ
ALIASES = {"Super Critical Chance": "Super Crit Chance", "Super Critical Mult": "Super Crit Mult",
           "Defense %": "Defense Percent", "Thorn Damage": "Thorns", "Coin / Kill Bonus": "Coins / Kill Bonus"}


def main(sdk: str, out: str | None = None) -> None:
    sdk_p = Path(sdk)
    table = json.loads((sdk_p / "src/data/workshop/table.json").read_text())
    cat = json.loads((ROOT / "data/sources/game_export/export_catalog.json").read_text())["workshop"]
    names = [n for g in ("attack", "defense", "utility") for n in cat.get(g, []) if n]
    rev = subprocess.run(["git", "-C", sdk, "rev-parse", "--short", "HEAD"], capture_output=True, text=True).stdout.strip()
    stats = {}
    for n in names:
        t = table.get(ALIASES.get(n, n))
        if not t:
            raise SystemExit(f"not in the SDK table: {n}")
        levels = sorted(int(k) for k in t)
        stats[n] = {"max_level": levels[-1], "first_level": levels[0],
                    "value": [t[str(lv)]["value"] for lv in levels]}
    doc = {"name": "Мастерская: максимальный уровень и значение на каждом уровне (игровая таблица)",
           "source": {"repo": "https://github.com/TmRxJD/TheTowerSDK", "license": "MIT, (c) 2026 TmRxJD",
                      "file": "src/data/workshop/table.json", "commit": rev},
           "stats": stats}
    Path(out or ROOT / "data/sources/workshop/ws_game_table.json").write_text(json.dumps(doc, ensure_ascii=False))


if __name__ == "__main__":
    main(*sys.argv[1:])
