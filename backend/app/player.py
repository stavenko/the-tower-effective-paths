"""Player state: everything the paths need to know about the player.

This mirrors the `_IDS` sheet of the original spreadsheet (Labs, WS, WS+,
UWs, Cards, Themes/Relics, Vault, Bots, Modules, Guardians, Player & Stuff,
Perks). Parsers (app/parsers) turn an uploaded player file into this.
All names are the in-game names used by the spreadsheet tables.

Conventions (all paths must use them, so one player file feeds every path):
- labs / lab_targets: keys = lab names from DVT_Laboratory row 1.
- workshop / workshop_plus: keys = names from DVT_Workshop row 1
  (WS block for workshop, "Workshop +" block for workshop_plus).
- uws / uw_plus: {"Golden Tower": {"unlocked": 1, "<stat>": level, ...}},
  stat names as in DVT_UWs headers ("Bonus", "Duration", "Cooldown", ...).
- cards: {"Coins": {"level": 1..7, "mastery": 0..N, "active": bool}}.
- modules: {"cannon"|"armor"|"generator"|"core": {"name": unique effect name,
  "rarity": "Legendary"|..., "level": int,
  "substats": [{"name": str, "rarity": str}],
  "assist": {same shape} | None}}.
- relics / themes: bonus name -> numeric value (totals as in _IDS).
- vault: name from DVT_VAULT column A -> level.
- bots: {"Golden Bot": {"<stat>": level}}; guardians likewise.
- perks: free-form dict documented in the path module that reads it.
- player: "Player & Stuff" values (tier, wave, ...).
- settings.extra: path-specific user inputs (e.g. "bh_enemy_death_pct");
  every path must have sensible defaults equal to the spreadsheet defaults.
"""
from __future__ import annotations

import copy
from dataclasses import asdict, dataclass, field
from typing import Any


@dataclass
class Settings:
    # cost mode for time paths: "D+FT" | "Max(D,FT)" | "DO" | "FTO"
    cost_mode: str = "D+FT"
    lab_speedup: float = 1.0          # lab speed-up multiplier (x1, x1.5, ...)
    coin_per_hour: float = 100_000.0  # farming coins per hour
    steps: int = 50                   # path length
    # "+N levels per upgrade" limit in one path; None = each path's spreadsheet default
    max_levels_per_upgrade: int | None = None
    extra: dict[str, Any] = field(default_factory=dict)  # per-path user inputs


@dataclass
class PlayerState:
    labs: dict[str, int] = field(default_factory=dict)            # lab -> level
    lab_targets: dict[str, int] = field(default_factory=dict)     # optional target levels
    workshop: dict[str, int] = field(default_factory=dict)        # WS upgrade -> level
    workshop_plus: dict[str, int] = field(default_factory=dict)   # WS+ -> level
    uws: dict[str, dict[str, int]] = field(default_factory=dict)  # UW -> {stat: level}, "unlocked": 0/1
    uw_plus: dict[str, dict[str, int]] = field(default_factory=dict)
    cards: dict[str, dict[str, Any]] = field(default_factory=dict)  # card -> {level, mastery, active}
    modules: dict[str, dict[str, Any]] = field(default_factory=dict)  # cannon/armor/generator/core -> {...}
    relics: dict[str, float] = field(default_factory=dict)        # bonus name -> value
    themes: dict[str, float] = field(default_factory=dict)
    vault: dict[str, int] = field(default_factory=dict)
    bots: dict[str, dict[str, int]] = field(default_factory=dict)
    guardians: dict[str, dict[str, int]] = field(default_factory=dict)
    perks: dict[str, Any] = field(default_factory=dict)
    player: dict[str, Any] = field(default_factory=dict)          # "Player & Stuff": tier, wave, coins/hour...
    settings: Settings = field(default_factory=Settings)

    def clone(self) -> "PlayerState":
        return copy.deepcopy(self)

    def to_dict(self) -> dict:
        return asdict(self)

    @classmethod
    def from_dict(cls, d: dict) -> "PlayerState":
        d = dict(d)
        s = Settings(**d.pop("settings", {}) or {})
        known = {k: d[k] for k in cls.__dataclass_fields__ if k in d and k != "settings"}
        return cls(settings=s, **known)
