"""Player state: everything the paths need to know about the player.

This mirrors the `_IDS` sheet of the original spreadsheet (Labs, WS, WS+,
UWs, Cards, Themes/Relics, Vault, Bots, Modules, Guardians, Player & Stuff,
Perks). Parsers (app/parsers) turn an uploaded player file into this.

CANONICAL SCHEMA. Every path module and the profile read only these keys.
`app.player_schema.normalize()` rewrites alternate spellings (listed as
"legacy") to them and fills the defaults; PlayerState.from_dict and
compute.compute_all call it, so a parser may emit either spelling.

labs: {lab: int}                      lab name as in DVT_Laboratory row 1
    (matched case-insensitively); card masteries are the labs
    "<Card> Mastery" (e.g. "Coins Mastery"), 0..9. Missing = 0.
lab_targets: {lab: int}               target level of a lab (paths do not go
    above it unless the path's "ignore targets" input is set). Missing = none.
    legacy: "uw:<UW>:<stat>" keys -> uw_targets.
uw_targets: {UW: {stat: int}}         target level of a UW / UW+ stat;
    -1 = keep the UW+ stat locked. legacy: uws[UW]["targets"], "Lo..." text.
workshop: {name: int}                 WS levels (in-game names: "Damage",
    "Coin / Kill Bonus", "Package Chance", "Max Recovery", "Free Attack
    Upgrade", "Super Critical Chance", "Rend Armor Chance", ...).
    legacy: "Recovery Package Chance" -> "Package Chance",
    "Max Amount" -> "Max Recovery" (the max is kept).
workshop_plus: {name: int}            WS+ (Workshop Enhancement) levels, names
    of DVT_Workshop "Workshop +" ("Coin Bonus", "Damage/Meter", ...).
    legacy: "<name> +".
uws: {UW: {"unlocked": bool, <stat>: int}}   base UW stats as in
    data/sources/uws/uw_upgrades.json ("Golden Tower": Multiplier, Duration,
    Cooldown; "The Dome": Block, Amplification, Cooldown; ...).
    unlocked default = entry present and non-empty.
uw_plus: {UW: {"unlocked": bool, <UW+ stat>: int}}  UW+ stat ("Golden
    Combo", "Kill Wall", "Cover Fire", "Light Range", "Death Creep",
    "Chrono Loop", "Charged Mines", "Smite", "Consume", "Preservation").
    Locked UW+ = unlocked False and no stat; unlocked without a level = 0.
    legacy: UW+ stats given in uws[UW]; "Locked" text; key "<UW> +".
cards: {card: {"level": int 1..7, "active": bool, "mastery_unlocked": bool}}
    card names as in cards.json ("Recovery Package Chance"); active = in the
    preset used by the paths; level default 1 ("Locked" -> 1).
    legacy: "mastery": bool (= mastery_unlocked) or int (= mastery level:
    mastery_unlocked = level > 0 and labs["<Card> Mastery"] when missing);
    "<card> Card"; "Recovery Package".
modules: {"cannon"|"armor"|"generator"|"core": {
        "name": str (unique effect, "" = none), "rarity": "Epic"|"Legendary"|
        "Mythic"|"Ancestral"|"Ancestral 2*"|..., "level": int,
        "substats": [{"name": str, "rarity": str, "value"?: float}],
        "assist": {"name", "rarity", "level", "substats"} | None,
        "assist_unlocked": bool       (_IDS!BG2; default = assist present),
        "assist_rarity_cap": str      (_IDS!BG3; default "Epic"),
        "assist_bonus_level": int     (stone level of the assist multiplier cap, 0..99),
        "assist_substat_level": int}} (stone level of the assist substat cap, 0..69)
    legacy: assist_bonus_stone / assist_substat_stone; assist.bonus_level /
    assist.substat_level / assist.rarity_cap.
relics: {bonus type: float}           summed relic bonuses (fractions) by the
    bonus types of relics.json ("Coins", "Damage", "Lab Speed", "Health",
    "Crit Factor", ...). legacy: owned relic names ({"Copper Badge": 1}).
themes: {"TS Coin Bonus": float}      themes/songs coin multiplier (default 1).
vault: {name: int}                    vault (keys) levels, DVT_VAULT column A.
bots: {bot: {"unlocked": bool, "synced": bool, <stat>: int}}  bot_upgrades.json
    stats ("Bonus", "Duration", "Cooldown", "Range", "Echoing Shot", ...);
    synced = the bot's "Sync" toggle (_IDS!BA6). unlocked default = present.
guardians: {guardian: {"unlocked": bool, <stat>: int}}
perks: {"enabled": bool, "active": [perk name]}  names as in _IDS ("All Coin
    Bonus", "Damage", "Max Health", "Defense %", "Black Hole Duration", ...);
    enabled default True. legacy: {"selected": [...]}, {name: true}.
player: "Player & Stuff":
    tier: int (highest tier reached, default 1)
    farming_tier: int | "Tourney" (default tier)
    coin_multiplier: float (default 1; "x1.5" accepted)
    wave: int (optional, informative)
    tier_pbs: {"<tier>": wave} best wave per tier (lab unlock checks)
    dissonant_pbs: {"Attack"|"Defense"|"Utility"|"Ultimate Weapon": [24 PBs]}
        best wave per tier T1..T24 (dissonant echo labs); legacy key
        "dissonance_pbs", dict forms {"1"|"T1"|"Tier 1": wave}.
    uws_unlocked: int (owned UWs, default = count of unlocked uws)
    uwp_unlocked: int (owned UW+, default = count of unlocked uw_plus)
    rend_unlocked: bool (_IDS!E19; default = Max Rend Armor Multiplier lab > 0
        or Rend Armor Chance WS > 0)
settings: Settings below; settings.extra = path-specific sheet inputs, each
    path documents its keys and uses the spreadsheet defaults.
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
    uw_targets: dict[str, dict[str, int]] = field(default_factory=dict)  # UW -> {stat: target}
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
        known = {k: copy.deepcopy(d[k]) for k in cls.__dataclass_fields__ if k in d and k != "settings"}
        from .player_schema import normalize
        return normalize(cls(settings=s, **known))
