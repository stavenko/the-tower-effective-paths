"""eDamage objective (port of sheets 'eDamage', 'eDamage Stone', 'eDamage Keys').

The three damage paths share one objective: the sheet's `eDamage` value
    FJ = Base * (BulletCrit * BulletMults * SL + UWs * UWCrit) * Slow
(eDamage!FJ5; 'eDamage Stone'!FF5 and 'eDamage Keys'!DQ5 compute the same
number from the same inputs). It is implemented once in `edamage()`; every
path just varies a different set of inputs ("vars").

Vars (keys of the level dicts the engine passes around):
    lab:<lab name>          laboratory level
    wsp:<WS+ name>          Workshop Enhancement level
    mod:cannon|cannon_assist|core|core_assist   module levels
    vault:<vault name>      vault (keys) level
    uw:<UW>:<stat>          UW / UW+ stat level (-1 = locked)
    mastery:<card>          card mastery unlocked (0/1)
    tier:<unique effect>    assist unique effect tier (1..4, 0 = none)
    assist:cannon_bonus|cannon_sub|armor_sub|core_bonus|core_sub   assist stone levels

Player input conventions used here (in addition to app/player.py):
- cards[name] = {"level", "mastery", "active"}: "active" = card is in the
  preset, "mastery" truthy = mastery unlocked; mastery *levels* are the labs
  "<Card> Mastery" (e.g. labs["Damage Mastery"]).
- modules[slot]["assist"] may carry "bonus_level" and "substat_level" (stone
  levels of the assist module bonus / substat lab, 0..99 / 0..69) and
  "rarity_cap" (assist rarity cap, default "Ancestral").
- uws[uw][stat] = level; UW+ stats ("Kill Wall", "Cover Fire", "Light Range",
  "Death Creep", "Chrono Loop", "Charged Mines") are read from uw_plus[uw]
  (or uws[uw]); missing = locked.
- perks: {"<perk name>": true} or {"selected": [names]}; names as in the
  sheet: "Damage", "Bounce Shot", "Damage / Boss Health",
  "- Enemies Damage / - Damage", "Wave on Death Wave (Effect Wave)",
  "Spotlight Damage Bonus", "More Smart Missiles", "Chain Lightning Damage",
  "Extra set of Inner Mines".
- bots: {"Amplify Bot": {"Bonus": l, "Range": l, "Duration": l,
  "Cooldown": l, "Echoing Shot": l, "synced": bool}, "Bot Bot": {...}};
  a bot is owned when its key is present.
- player["dissonant_pbs"] = {"Attack": [T1..T24 PB], "Ultimate Weapon": [...]}.
- relics: "Damage", "Attack Speed", "Crit Chance", "Crit Factor",
  "Damage / Meter", "Super Critical Chance", "Super Critical Mult",
  "Ultimate Damage", "Lab Speed" (fractions).
- settings.extra (sheet user inputs, defaults = sheet defaults): see EXTRA.
"""
from __future__ import annotations

import math
import weakref
from functools import lru_cache

from .. import game_data as gd

# --------------------------------------------------------------------------
# sheet user inputs (eDamage!AW13:AX46 etc.) with the sheet's defaults
EXTRA = {
    "dmg_run_type": "Tourney",        # AW19: Farming | Tourney | Attack Disso | UW Disso | Util Disso
    "dmg_sim_tier": "Tourney",        # AW20: "Tourney" or "Tier N" (perks only when not Tourney)
    "dmg_target_mode": "All",         # AX46: All | Single
    "dmg_cards_on": True,             # AX48
    "dmg_bots_on": True,              # AX81
    "dmg_hide_non_unlocked_labs": False,  # AX22 (needs unlock data; not applied)
    "dmg_ignore_lab_targets": False,  # AX25
    "dmg_ignore_uw_targets": False,   # AX27
    "dmg_hide_uw_cooldown": False,    # AX28
    "dmg_hide_non_uw": False,         # AX29
    "dmg_lab_limit": "All",           # DL67 (levels above start per lab)
    "dmg_wsplus_limit": "All",        # DL68
    "dmg_module_limit": "1 level",    # DL69/DL70
    "dmg_sm_hits": 10.0,              # AX30
    "dmg_sm_enemies": 20.0,           # AX31
    "dmg_ps_enemies": 20.0,           # AX32
    "dmg_ps_ticks": 30.0,             # AX33
    "dmg_cf_slow": True,              # AX34
    "dmg_ilm_enemies": 50.0,          # AX35
    "dmg_ilm_hits": 15.0,             # AX36
    "dmg_uwp_lookahead": 5,           # AX37
    "dmg_fps": 120.0,                 # AX40
    "dmg_dpm_range": 0.8,             # AX41
    "dmg_pf_cash": "4B",              # AX43
    "dmg_elites_per_wave": 3.0,       # AX44
    "dmg_avg_mastery": None,          # AX45 (None = EPG_AVERAGE_MASTERY_LEVEL)
    "dmg_ps_beta": True,              # AG17
    "dmg_ilm_min_cd": 37.0,           # DL77
    "dmg_perk_damage_qty": 5.0,       # AU71
    "dmg_perk_bounce_qty": 3.0,       # AU72 (AW72 = 2 * AU72)
    "dmg_rend_unlocked": None,        # AJ71 ('_IDS'!E19); None = derive from player
}

UW_STATS = {
    "Death Wave": ["Damage", "Quantity", "Cooldown", "Kill Wall"],
    "Chain Lightning": ["Damage", "Quantity", "Chance"],
    "Smart Missiles": ["Damage", "Quantity", "Cooldown", "Cover Fire"],
    "Spotlight": ["Multiplier", "Angle", "Quantity", "Light Range"],
    "Poison Swamp": ["Damage", "Duration", "Cooldown", "Death Creep"],
    "Inner Land Mines": ["Damage", "Quantity", "Cooldown", "Charged Mines"],
    "Chrono Field": ["Speed Reduction", "Chrono Loop"],
}
UW_PLUS = {"Kill Wall", "Cover Fire", "Light Range", "Death Creep", "Chrono Loop", "Charged Mines"}

# unique effects: (slot, values by Epic/Legendary/Mythic/Ancestral)
UNIQUE = {
    "Astral Deliverance": ("cannon", (0.2, 0.4, 0.6, 0.8)),
    "Being Annihilator": ("cannon", (0.05, 0.07, 0.1, 0.14)),
    "Amplifying Strike": ("cannon", (5, 11, 18, 26)),
    "Dimension Core": ("core", (5, 10, 15, 20)),
    "Tactical Barrage": ("core", (14, 10, 6, 2)),
    "Galaxy Compressor": ("generator", (-10, -13, -17, -20)),
    "Project Funding": ("generator", (0.125, 0.25, 0.5, 1)),
    "Infinity Threshold": ("generator", (1000, 2000, 3000, 4000)),
    "Anti-Cube Portal": ("armor", (10, 15, 20, 25)),
    "Space Displacer": ("armor", (0.15, 0.2, 0.25, 0.3)),
}
RARITIES = ("Epic", "Legendary", "Mythic", "Ancestral")

CANNON_SUBS = ["Attack Speed", "Critical Chance", "Critical Factor", "Attack Range", "Damage / Meter",
               "Super Crit Chance", "Super Crit Multi", "Max Rend Armor Multi", "MultiShot Chance",
               "Multishot Targets", "Rapid Fire Chance", "Rapid Fire Duration", "Bounce Shot Chance",
               "Bounce Shot Targets"]
CORE_SUBS = ["Death Wave - Damage", "Death Wave - Quantity", "Death Wave - Cooldown", "Spotlight - Bonus",
             "Spotlight - Angle", "Smart Missiles - Damage", "Smart Missiles - Quantity",
             "Smart Missiles - Cooldown", "Chain Lightning - Damage", "Chain Lightning - Quantity",
             "Chain Lightning - Chance", "Poison Swamp - Damage", "Chrono Field - Speed Reduction",
             "Inner Land Mines - Damage", "Inner Land Mines - Quantity", "Inner Land Mines - Cooldown"]
ARMOR_SUBS = ["Shockwave Frequency", "Land Mine Chance"]
GEN_SUBS = ["Package Chance"]


# --------------------------------------------------------------------------
# game-data helpers (DVT_* functions)

def _n(x, d=0.0):
    return gd.num(x, d)


@lru_cache(maxsize=None)
def _uw_cols(uw: str, stat: str) -> int | None:
    rows = gd.sheet("DVT_UWs")
    r1, r2 = rows[0], rows[1]
    start = None
    for c in range(11, len(r1)):
        if r1[c] == uw:
            start = c
            break
    if start is None:
        return None
    for c in range(start, start + 8):
        if c < len(r2) and isinstance(r2[c], str) and r2[c].strip() == stat:
            return c
    return None


@lru_cache(maxsize=None)
def uw_stat(uw: str, stat: str, level: int):
    """DVT_UW_STAT; "Locked" for level -1, "" past the table."""
    if level is None or level < 0:
        return "Locked"
    c = _uw_cols(uw, stat)
    if c is None:
        return ""
    rows = gd.sheet("DVT_UWs")
    r = 3 + int(level)
    if r >= len(rows) or c >= len(rows[r]):
        return ""
    v = rows[r][c]
    return "" if v in (None, "") else v


@lru_cache(maxsize=None)
def uw_cost(uw: str, stat: str, level: int):
    c = _uw_cols(uw, stat)
    if c is None or level < 0:
        return None
    rows = gd.sheet("DVT_UWs")
    r = 3 + int(level)
    if r >= len(rows) or c + 1 >= len(rows[r]):
        return None
    v = rows[r][c + 1]
    return None if v in (None, "") else float(v)


def uwp_unlock_cost(count_unlocked_plus: int, offset: int):
    """EP_NEXT_UWP_COST_OFFSET: DVT_UWs!E6:E15[count + 1 + offset]."""
    col = gd.rng("DVT_UWs!E6:E15")
    i = count_unlocked_plus + offset
    if 0 <= i < len(col) and col[i] not in (None, ""):
        return float(col[i])
    return None


@lru_cache(maxsize=None)
def ws_value(stat: str, level: int):
    rows = gd.sheet("DVT_Workshop")
    hdr = rows[0]
    for c in range(1, 7):
        if hdr[c] == stat:
            r = level + 1
            return _n(rows[r][c]) if r < len(rows) else 0.0
    raise KeyError(stat)


@lru_cache(maxsize=None)
def ws_dpm(level: int) -> float:
    rows = gd.sheet("WSValues")
    r = level + 1
    if r < len(rows) and _n(rows[r][2], -1) == level:
        return _n(rows[r][3]) / 1000
    for row in rows[1:]:
        if _n(row[2], -1) == level:
            return _n(row[3]) / 1000
    raise KeyError(level)


@lru_cache(maxsize=None)
def _wsp_col(name: str) -> int:
    hdr = gd.sheet("DVT_Workshop")[0]
    for c in range(8, 26):
        if hdr[c] == name:
            return c
    raise KeyError(name)


def wsp_cost_raw(name: str, level: int) -> float | None:
    rows = gd.sheet("DVT_Workshop")
    r = level + 1
    if level < 1 or r >= len(rows):
        return None
    v = rows[r][_wsp_col(name)]
    return None if v in (None, "") else float(v)


@lru_cache(maxsize=None)
def wsp_cum_raw(name: str, level: int) -> float:
    """Sum of WS+ costs for levels 1..level."""
    s = 0.0
    for l in range(1, level + 1):
        s += wsp_cost_raw(name, l) or 0.0
    return s


@lru_cache(maxsize=None)
def vault_row(name: str):
    for row in gd.sheet("DVT_VAULT")[1:]:
        if row and row[0] == name:
            return row
    raise KeyError(name)


def vault_max(name: str) -> int:
    return int(_n(vault_row(name)[1]))


def vault_cost(name: str, level: int):
    row = vault_row(name)
    l = min(level, vault_max(name))
    c = 1 + l
    if l < 1 or c >= len(row) or row[c] in (None, ""):
        return None
    return float(row[c])


@lru_cache(maxsize=None)
def bot_stat(bot: str, stat: str, level: int):
    rows = gd.sheet("DVT_Bot")
    r1, r2 = rows[0], rows[1]
    start = r1.index(bot)
    for c in range(start, start + 10):
        if r2[c] == stat:
            return _n(rows[3 + level][c])
    raise KeyError((bot, stat))


_MOD_STEPS = None


def _mod_tables():
    global _MOD_STEPS
    if _MOD_STEPS is None:
        rows = gd.sheet("DVT_Modules")
        base = {rows[r][0]: rows[r] for r in range(2, 17)}
        steps = [rows[r] for r in range(20, 31)]
        _MOD_STEPS = (base, steps)
    return _MOD_STEPS


@lru_cache(maxsize=None)
def modstat(rarity: str | None, level: int, col: int) -> float:
    """MODSTAT_CANNON (col=1) / MODSTAT_CORE (col=4)."""
    if not rarity or not level or level <= 0:
        return 1.0
    base, steps = _mod_tables()
    key = rarity.split(" ")[0]
    b = _n(base[key][col])
    tot = 0.0
    for i in range(len(steps) - 1):
        lo, hi = _n(steps[i][0]), _n(steps[i + 1][0])
        inc = _n(steps[i][col])
        if level > hi:
            tot += (hi - lo) * inc
        elif level >= lo:
            tot += (level - lo) * inc
    mult = 1.0
    if rarity.endswith("*"):
        mult = 1 + _n(rarity[10:11]) * 0.04
    return round((b + tot) * mult + 1, 3)


@lru_cache(maxsize=None)
def module_coin_cost(level: int):
    col = gd.rng("DVT_Modules!N4:N157")
    i = level - 1
    if 0 <= i < len(col) and col[i] not in (None, ""):
        return float(col[i])
    return None


@lru_cache(maxsize=None)
def substat_value(name: str, rarity: str) -> float:
    rows = gd.sheet("DVT_Modules")
    rcol = {"Common": 25, "Rare": 27, "Epic": 29, "Legendary": 31, "Mythic": 33, "Ancestral": 35}
    rk = (rarity or "").split(" ")[0].replace("+", "")
    c = rcol.get(rk)
    for row in rows[2:]:
        if len(row) > 23 and row[23] == name:
            return _n(row[c]) if c is not None and c < len(row) else 0.0
    return 0.0


def unformat_number(s) -> float:
    if isinstance(s, (int, float)):
        return float(s)
    s = str(s).strip().upper()
    mult = {"K": 1e3, "M": 1e6, "B": 1e9, "T": 1e12, "Q": 1e15}
    if s and s[-1] in mult:
        return float(s[:-1]) * mult[s[-1]]
    return float(s)


def limit_value(text) -> int:
    """EPG_MODULE_LEVEL_LIMIT for "All" / "None" / "<n> level(s)"."""
    if isinstance(text, (int, float)):
        return int(text)
    raw = str(text).split(" ")[0].lower()
    if raw == "none":
        return 0
    if raw == "all":
        return 300
    try:
        return int(float(raw))
    except ValueError:
        return 0


# --------------------------------------------------------------------------
# named functions (EPD_* / EP_* / STAT_* / TTG_*)

_K = [0, 1, 2, 2.5, 3, 3.5, 4, 4.5, 5, 5.5, 6, 6.5, 7, 7.5, 8, 8.5, 9, 9.5, 10, 11, 12, 13, 14, 15, 16]
_R = [1, 1, 0.96, 0.93, 0.9, 0.87, 0.84, 0.81, 0.79, 0.77, 0.75, 0.73, 0.71, 0.69, 0.67, 0.65, 0.63,
      0.61, 0.58, 0.56, 0.54, 0.53, 0.52, 0.51, 0.505]
_B = [k * r for k, r in zip(_K, _R)]


def bullet_per_second(aspd: float) -> float:
    s = max(aspd, 0.0)
    if s >= 42:
        return s * 0.375
    if s >= 16:
        k = int(s)
        f0 = k * (0.505 - 0.005 * (k - 16))
        f1 = (k + 1) * (0.505 - 0.005 * (k - 15))
        return f0 + (s - k) * (f1 - f0)
    i0 = max(i for i, k in enumerate(_K) if k <= s)
    i1 = min(i for i, k in enumerate(_K) if k >= s)
    if i0 == i1:
        return _B[i0]
    return _B[i0] + (s - _K[i0]) * (_B[i1] - _B[i0]) / (_K[i1] - _K[i0])


def game_speed(d: float) -> float:
    for th, f in ((5, 0.8), (4.5, 0.82), (4, 0.84), (3.5, 0.88), (3, 0.92), (2.5, 0.95), (2, 1)):
        if d >= th:
            return d * f
    return d * 1.07


def disso_boost(tier_pb, tiers_pb, echo_level):
    """TTG_DISSONANT_ATTACK_BOOST / _UW_BOOST / _BOOST (identical bodies)."""
    w = lambda x: (min(5000.0, _n(x)) / 5000.0) ** 1.75
    cur = w(tier_pb)
    others = sum(w(x) for x in tiers_pb) - cur
    return 1 + 4 * (others * ((echo_level + 1) * 0.005) + cur)


def shockwave_damage(acp, sw_size_ws, sw_size_lab, sw_freq_ws, sw_freq_vault, sw_freq_sub):
    if acp == 0:
        return 1.0
    size = 0.6 + 0.05 * sw_size_ws + sw_size_lab / 20
    freq = max(7, 20 - 0.15 * sw_freq_ws + sw_freq_vault + sw_freq_sub) + size / 2
    return 1 + (acp - 1) * (7 / freq)


def crit_chance(ws, has_card, card_level, relic, vault, sub, has_mastery, mastery_level):
    card = (0.04 + 0.01 * card_level + (0.01 * (1 + mastery_level) if has_mastery else 0)) if has_card else 0
    return 0.01 + 0.01 * ws + relic + vault + sub + card


def critical(cc, cf, scc, scm, ba):
    ccm = min(1.0, cc)
    normal = (1 - ccm) + (ccm * cf * (1 - scc) + ccm * cf * scc * scm)
    sc = ccm * scc
    p0 = 1 / (1 + ba * sc)
    ps = (ba * sc) / (1 + ba * sc)
    return p0 * normal + ps * cf * scm


def uw_critical(cc, cf, scc, scm):
    return (1 + cc * cf) * (1 + cc * scc * scm)


def bounceshot(bsc, bst, ad):
    n = int(bst)
    return 1 + sum((bsc ** k) * ((1 + ad) ** k) for k in range(1, n + 1))


def aspd_f(ws, wsp, lab, has_card, card_level, sub, relic, vault, has_mastery, mastery_level):
    card = (1.1 + card_level * 0.15) * (1 + 0.03 * (1 + mastery_level) if has_mastery else 1) if has_card else 1
    return ((1 + 0.05 * ws) * (1 + 0.02 * lab) * card + sub) * (1 + 0.01 * wsp) * (1 + relic) * (1 + vault)


def rapidfire(chance, duration, aspd, fps, speed, lss):
    s = bullet_per_second(aspd)
    ts = game_speed(speed)
    cap = 1e300 if lss else fps / ts
    base = min(s, cap)
    m = 3.75 if aspd < 2.3 else 3.65 if aspd < 4 else 3.5 if aspd < 8 else 3.35
    if chance <= 0 or duration <= 0 or base <= 0:
        return 1.0
    active = 0.9 * duration
    up = active / (active + 0.75 + 1 / (chance * base))
    return ((1 - up) * base + up * min(m * s, cap)) / base


def fudds_range(r):
    cap = min(r, 220)
    over = max(cap - 80, 0)
    ratio = round(over / 140, 4)
    disc = round(ratio * 0.16, 4)
    return r * (1 - disc)


def st_bonus(card_level, lab_level):
    return (2.1 + card_level * 0.4 + (0.1 if int(card_level) == 7 else 0)) * (1 + 0.03 * lab_level)


def sl_coverage(q, a):
    return min(1.0, q * (a + 4) / 360)


def heatup(m, hits):
    return m * (hits - 1) / 2 + 1


def sm_heatup(missile_amp, tb, hits):
    return heatup(1 + 1.5 * missile_amp * (2 if tb else 1), max(1, hits))


AOE = (0.05, 0.08, 0.11, 0.14, 0.17, 0.20, 0.25)


def aoe_boost(has, lvl):
    return 1 + AOE[int(lvl) - 1] if has else 1


def module_bonus(pb, pl, has_a, ab, stone, lab):
    """EPG_MODULE_BONUS."""
    return ((pb - 1) * (1 + pl / 100) + 1) * (((ab - 1) * (1 + stone + lab) * 0.01) + 1 if has_a else 1)


def assist_cap(has, stone, lab):
    return (1 + stone + lab) / 100 if has else 0.0


def cl_dps(dmg, q, ch, aspd, rf, ms, bs, gspeed, fps, lss):
    speed = game_speed(gspeed)
    fr = aspd * rf
    if lss:
        n = fr * speed / fps
        return dmg * q * ms * bs * (1 - (1 - ch) ** n) * n * fps / speed
    return dmg * q * ms * bs * ch * fr


def sm_dps(dmg, q, cd, cf, heat, aoe, tb, has_aoe, aoe_lvl):
    return heat * aoe * (2 if tb else 1) * (dmg * q / cd + cf) * aoe_boost(has_aoe, aoe_lvl)


def bot_range(tower_range, bot_r):
    rs = min(tower_range, 120)
    return ((1.3 - 0.7) * (rs - 30) / 90 + 0.7) * bot_r


def isnum(x):
    return isinstance(x, (int, float)) and not isinstance(x, bool)


# --------------------------------------------------------------------------
# per-player context

class Ctx:
    pass


_CACHE: dict[int, tuple] = {}

LAB_DEFS = [
    # (lab name, sheet max BD)
    ("Damage", 100), ("Damage Mastery", 9), ("Standard Perks Bonus", 25), ("Improve Trade-off Perks", 10),
    ("Shock Multiplier", 14), ("Demon Mode Mastery", 9), ("Starting Cash", 99), ("Cash Bonus", 99),
    ("Critical Chance Mastery", 9), ("Critical Factor", 99), ("Super Crit Chance", 50),
    ("Super Crit Multi", 40), ("Attack Speed", 99), ("Attack Speed Mastery", 9), ("Range", 80),
    ("Damage / Meter", 99), ("Range Mastery", 9), ("Super Tower Bonus", 30), ("Super Tower Mastery", 9),
    ("Max Rend Armor Multiplier", 30), ("Spotlight Missiles", 18), ("Swamp Rend", 30),
    ("Death Wave Damage Amplifier", 30), ("Missile Amplifier", 25), ("Inner Land Mine - Chrono Jump", 10),
    ("Ultimate Crit Mastery", 9), ("Assist Module Bonus - Cannon", 30), ("Assist Module Substats - Cannon", 30),
    ("Assist Module Substats - Armor", 30), ("Assist Module Bonus - Core", 30),
    ("Assist Module Substats - Core", 30), ("Primary Module Bonus - Cannon", 30),
    ("Primary Module Bonus - Core", 30), ("Dissonant Echo - Attack", 20),
    ("Dissonant Echo - Ultimate Weapons", 20),
]
LAB_MAX = dict(LAB_DEFS)
WSP_NAMES = ["Damage", "Cash Bonus", "Critical Factor", "Super Crit Mult", "Attack Speed", "Damage/Meter",
             "Rend Armor"]
VAULT_NAMES = ["Damage", "Cash Bonus", "Critical Chance", "Crit Factor", "Super Crit Chance", "Super Crit Mult",
               "Attack Speed", "Multishot Chance", "Damage / Meter", "Rapid Fire Chance", "Bounce Shot Chance",
               "Shockwave Frequency", "Ultimate Damage", "Chain Lightning Damage", "Smart Missile Damage",
               "Death Wave Damage", "Inner Land Mine Damage", "Swamp Damage", "Spotlight Bonus"]
MASTERY_CARDS = ["Damage", "Demon Mode", "Attack Speed", "Critical Chance", "Range", "Super Tower",
                 "Ultimate Crit"]


def ctx_for(p) -> Ctx:
    """Context built once per PlayerState object (cached by identity)."""
    key = id(p)
    hit = _CACHE.get(key)
    if hit is not None and hit[0]() is p:
        return hit[1]
    c = build_ctx(p)
    try:
        ref = weakref.ref(p)
    except TypeError:
        ref = (lambda obj: (lambda: obj))(p)
    _CACHE[key] = (ref, c)
    if len(_CACHE) > 64:
        for k in list(_CACHE)[:32]:
            _CACHE.pop(k, None)
    return c


def _truthy(x):
    if isinstance(x, str):
        return x.strip().lower() not in ("", "0", "false", "no", "locked")
    return bool(x)


def build_ctx(p) -> Ctx:
    c = Ctx()
    ex = dict(EXTRA)
    ex.update({k: v for k, v in (p.settings.extra or {}).items() if k in EXTRA and v is not None})
    c.ex = ex
    rt = ex["dmg_run_type"]
    c.run_type = rt
    c.attack_disso = rt == "Attack Disso"
    c.util_disso = rt == "Util Disso"
    c.uw_disso = rt == "UW Disso"
    c.tourney = rt == "Tourney"
    c.perks_on = str(ex["dmg_sim_tier"]) != "Tourney"
    c.single = ex["dmg_target_mode"] == "Single"
    c.cards_on = bool(ex["dmg_cards_on"])
    c.labs = {k: int(_n(v)) for k, v in (p.labs or {}).items()}
    c.lab_targets = {} if ex["dmg_ignore_lab_targets"] else dict(p.lab_targets or {})
    L = lambda n: c.labs.get(n, 0)
    c.L = L

    # perks
    pk = p.perks or {}
    sel = set(pk.get("selected", []) if isinstance(pk.get("selected"), list) else [])
    sel |= {k for k, v in pk.items() if k != "selected" and _truthy(v)}
    perk = lambda n: c.perks_on and n in sel
    c.perk = perk
    c.perk_dmg = perk("Damage")
    c.perk_bounce = perk("Bounce Shot")
    c.perk_boss = perk("Damage / Boss Health")
    c.perk_5050 = perk("- Enemies Damage / - Damage")
    c.perk_dw = perk("Wave on Death Wave (Effect Wave)")
    c.perk_sl = perk("Spotlight Damage Bonus")
    c.perk_sm = perk("More Smart Missiles")
    c.perk_cl = perk("Chain Lightning Damage")
    c.perk_ilm = perk("Extra set of Inner Mines")

    # cards
    cards = p.cards or {}

    def card(n):
        d = cards.get(n) or {}
        lvl = d.get("level", 1)
        lvl = 1 if lvl in (None, "Locked", "") else int(_n(lvl, 1))
        return bool(d.get("active")), max(1, lvl), _truthy(d.get("mastery", False))
    _card_memo = {}

    def card_cached(n):
        r = _card_memo.get(n)
        if r is None:
            r = _card_memo[n] = card(n)
        return r
    c.card = card_cached
    c.card_mastery_owned = {n: card(n)[2] for n in MASTERY_CARDS}

    # WS
    ws = p.workshop or {}
    W = lambda n: int(_n(ws.get(n, 0)))
    c.W = W
    c.ws = {n: W(n) for n in ["Attack Speed", "Critical Chance", "Critical Factor", "Range", "Damage / Meter",
                              "Multishot Chance", "Multishot Targets", "Rapid Fire Chance", "Rapid Fire Duration",
                              "Bounce Shot Chance", "Bounce Shot Targets", "Super Critical Chance",
                              "Super Critical Mult", "Shockwave Size", "Shockwave Frequency", "Land Mine Chance",
                              "Package Chance"]}
    rel = p.relics or {}
    R = lambda n: _n(rel.get(n, 0))
    c.rel = {n: R(n) for n in ["Damage", "Attack Speed", "Crit Chance", "Crit Factor", "Damage / Meter",
                               "Super Critical Chance", "Super Critical Mult", "Ultimate Damage", "Lab Speed"]}

    # modules
    mods = p.modules or {}

    def mod(slot):
        return mods.get(slot) or {}

    def assist(slot):
        a = mod(slot).get("assist")
        return a if isinstance(a, dict) and a.get("name") else None

    def unique_value(effect, assist_mode):
        slot, vals = UNIQUE[effect]
        m = assist(slot) if assist_mode else mod(slot)
        if not m or effect.lower() not in str(m.get("name", "")).lower():
            return 0.0
        rar = str(m.get("rarity", ""))
        idx = next((i for i, r in enumerate(RARITIES) if r in rar), None)
        if idx is None:
            return 0.0
        if assist_mode:
            cap = str(m.get("rarity_cap", "Ancestral"))
            ci = next((i for i, r in enumerate(RARITIES) if r in cap), 3)
            idx = min(idx, ci)
        return float(vals[idx])
    c.uprim = {e: unique_value(e, False) for e in UNIQUE}
    c.uassist = {e: unique_value(e, True) for e in UNIQUE}

    def subs(m, names):
        out = {n: 0.0 for n in names}
        if m:
            for s in m.get("substats") or []:
                if isinstance(s, dict) and s.get("name") in out:
                    out[s["name"]] += substat_value(s["name"], s.get("rarity", ""))
        return out
    c.sub_c, c.asub_c = subs(mod("cannon"), CANNON_SUBS), subs(assist("cannon"), CANNON_SUBS)
    c.sub_k, c.asub_k = subs(mod("core"), CORE_SUBS), subs(assist("core"), CORE_SUBS)
    c.sub_a, c.asub_a = subs(mod("armor"), ARMOR_SUBS), subs(assist("armor"), ARMOR_SUBS)
    c.sub_g, c.asub_g = subs(mod("generator"), GEN_SUBS), subs(assist("generator"), GEN_SUBS)
    c.has_assist = {s: assist(s) is not None for s in ("cannon", "armor", "generator", "core")}
    c.rar = {"cannon": mod("cannon").get("rarity") or "Common", "core": mod("core").get("rarity") or "Common"}
    c.arar = {s: (assist(s) or {}).get("rarity") for s in ("cannon", "core")}
    # generator assist substat cap (AM44 = IF(AL43, BQ5 + lab/100, 0))
    ag = assist("generator") or {}
    c.gen_cap = assist_cap(c.has_assist["generator"], _n(ag.get("substat_level", 0)),
                           L("Assist Module Substats - Generator"))

    # UWs
    uws, uwp = p.uws or {}, p.uw_plus or {}

    def owned(uw):
        d = uws.get(uw) or {}
        return _truthy(d.get("unlocked", 0)) or any(isnum(v) and k != "unlocked" for k, v in d.items())
    c.uw_owned = {uw: owned(uw) for uw in UW_STATS}
    c.uw_count = sum(1 for uw, d in uws.items() if isinstance(d, dict) and
                     (_truthy(d.get("unlocked", 0)) or any(isnum(v) for k, v in d.items() if k != "unlocked")))
    c.uwp_count = 0
    c.uw_start = {}
    for uw, stats in UW_STATS.items():
        for st in stats:
            src = (uwp.get(uw) or {}) if st in UW_PLUS else (uws.get(uw) or {})
            v = src.get(st, (uws.get(uw) or {}).get(st))
            if st in UW_PLUS:
                lvl = int(_n(v)) if isnum(v) or (isinstance(v, str) and v.strip().isdigit()) else -1
                if lvl >= 0:
                    c.uwp_count += 1
            else:
                lvl = int(_n(v)) if v is not None else 0
            c.uw_start[f"uw:{uw}:{st}"] = lvl
    c.uw_target = {}
    if not ex["dmg_ignore_uw_targets"]:
        for k, v in (p.lab_targets or {}).items():
            if str(k).startswith("uw:"):
                c.uw_target[k] = -1 if v == "Lo" else int(_n(v))

    # bots
    bots = p.bots or {} if ex["dmg_bots_on"] else {}
    amp, bb = bots.get("Amplify Bot"), bots.get("Bot Bot")
    lv = lambda b, s: int(_n((b or {}).get(s, 0)))
    all5 = all(n in bots for n in ("Flame Bot", "Thunder Bot", "Golden Bot", "Amplify Bot", "Bot Bot"))
    synced = bool(amp and bb and (amp.get("synced") and bb.get("synced")))
    ax83, ax85 = amp is not None, bb is not None
    at84 = lv(amp, "Echoing Shot") if amp and "Echoing Shot" in amp else -1
    at86 = lv(bb, "Maximum Power") if bb and "Maximum Power" in bb else -1
    ax84 = ax83 and all5 and at84 >= 0
    ax86 = ax85 and all5 and at86 >= 0
    c.lss = L("Light Speed Shots") > 0
    bb62 = (3 + at84) * (1.25 + 0.05 * at86 if (ax86 and synced) else 1) if ax84 else 1
    c.bb63 = bb62 if c.lss else math.ceil(bb62)
    c.bb64 = max(1, int(bb62 / 3)) if bb62 > 1 else 1
    au83 = bot_stat("Amplify Bot", "Bonus", lv(amp, "Bonus")) if ax83 else 1
    au85 = bot_stat("Bot Bot", "Bonus", lv(bb, "Bonus")) if ax85 else 1
    c.bb65 = au83 * (au85 if (synced and ax85) else 1) if ax83 else 1
    c.amp_range = bot_stat("Amplify Bot", "Range", lv(amp, "Range"))
    c.amp_dur = bot_stat("Amplify Bot", "Duration", lv(amp, "Duration"))
    c.amp_cd = bot_stat("Amplify Bot", "Cooldown", lv(amp, "Cooldown"))

    # misc constants
    c.fps = float(ex["dmg_fps"])
    c.gspeed = 5.0 if c.tourney else 6.25          # AX39
    c.dpm_range = float(ex["dmg_dpm_range"])
    c.pf_cash = unformat_number(ex["dmg_pf_cash"])  # DL75 / AX43
    act_wa, lvl_wa, _ = card("Wave Accelerator")
    c.dl7 = 26 + 9 * ((1 - (0.26 + 0.04 * lvl_wa)) if (c.cards_on and act_wa) else 1)
    eb_act = card("Enemy Balance")[0]
    c.dl10 = 56 / 100 * 8 * (1.8 if eb_act else 1)  # summon guardian adds 0 (0/1*2 in sheet)
    c.dl79 = 1 if c.single else float(ex["dmg_sm_enemies"])
    c.dl80 = 1 if c.single else float(ex["dmg_ps_enemies"])
    c.dl81 = 1 if c.single else float(ex["dmg_ilm_enemies"])
    pbs = (p.player or {}).get("dissonant_pbs") or {}

    def pblist(k):
        v = pbs.get(k) or []
        if isinstance(v, dict):
            return [_n(v.get(f"T{i}", v.get(str(i), 0))) for i in range(1, 25)]
        return [_n(x) for x in list(v)[:24]]
    c.pb_attack, c.pb_uw = pblist("Attack"), pblist("Ultimate Weapon")
    tier = str(ex["dmg_sim_tier"])

    def cur_pb(lst):
        if c.tourney or not tier.startswith("Tier"):
            return 0.0
        try:
            t = int(tier.split()[-1])
        except ValueError:
            return 0.0
        return min(5000.0, lst[t - 1]) if 0 < t <= len(lst) else 0.0
    c.dl13, c.dl40 = cur_pb(c.pb_attack), cur_pb(c.pb_uw)
    _w = lambda x: (min(5000.0, _n(x)) / 5000.0) ** 1.75
    # (current, others) of TTG_DISSONANT_*_BOOST, independent of the echo level
    c.disso_att = (_w(c.dl13), sum(_w(x) for x in c.pb_attack) - _w(c.dl13))
    c.disso_uw = (_w(c.dl40), sum(_w(x) for x in c.pb_uw) - _w(c.dl40))
    gc = c.uprim["Galaxy Compressor"] + c.uassist["Galaxy Compressor"]
    if gc == 0:
        c.ax42 = 0
    elif c.tourney:
        c.ax42 = 5
    else:
        try:
            t = int(tier.split()[-1])
        except ValueError:
            t = 1
        c.ax42 = 10 if t < 14 else {14: 9, 15: 8, 16: 7, 17: 6}.get(t, 5)
    rend = ex["dmg_rend_unlocked"]
    if rend is None:
        rend = L("Max Rend Armor Multiplier") > 0 or W("Rend Armor Chance") > 0
    c.rend = bool(rend)
    c.ps_beta = bool(ex["dmg_ps_beta"])
    am = ex["dmg_avg_mastery"]
    if am is None:
        owned_lvls = [L(f"{n} Mastery") for n in MASTERY_CARDS if c.card_mastery_owned.get(n)]
        am = round(sum(owned_lvls) / len(owned_lvls)) if owned_lvls else 0
    c.avg_mastery = int(am)
    c.lab_speed_total = (1 + 0.02 * L("Labs Speed")) * (1 + c.rel["Lab Speed"])
    c.lab_coin_disc = 0.003 * L("Labs Coin Discount")
    c.vault = {k: int(_n(v)) for k, v in (p.vault or {}).items()}
    c.wsp_disc_vault = 1 - c.vault.get("Enhancements Discount", 0) * 0.025
    c.ws_enh = L("Workshop Enhancements") == 1
    c.mod_coin_disc = 1 - L("Module Coin Cost") * 0.01

    # starting values of every var
    b = {}
    for n, _mx in LAB_DEFS:
        b[f"lab:{n}"] = L(n)
    # Range lab: MIN(lab, preset range, 80)
    b["lab:Range"] = min(L("Range"), 80)
    wsp = p.workshop_plus or {}
    for n in WSP_NAMES:
        b[f"wsp:{n}"] = int(_n(wsp.get(n, 0)))
    b["mod:cannon"] = int(_n(mod("cannon").get("level", 0)))
    b["mod:core"] = int(_n(mod("core").get("level", 0)))
    b["mod:cannon_assist"] = int(_n((assist("cannon") or {}).get("level", 0)))
    b["mod:core_assist"] = int(_n((assist("core") or {}).get("level", 0)))
    for n in VAULT_NAMES:
        b[f"vault:{n}"] = c.vault.get(n, 0)
    b.update(c.uw_start)
    for n in MASTERY_CARDS:
        b[f"mastery:{n}"] = 1 if c.card_mastery_owned[n] else 0
    for e, (slot, vals) in UNIQUE.items():
        v = c.uassist[e]
        b[f"tier:{e}"] = (vals.index(v) + 1) if v in vals else 0
    ac, aa, ak = assist("cannon") or {}, assist("armor") or {}, assist("core") or {}
    b["assist:cannon_bonus"] = int(_n(ac.get("bonus_level", 0)))
    b["assist:cannon_sub"] = int(_n(ac.get("substat_level", 0)))
    b["assist:armor_sub"] = int(_n(aa.get("substat_level", 0)))
    b["assist:core_bonus"] = int(_n(ak.get("bonus_level", 0)))
    b["assist:core_sub"] = int(_n(ak.get("substat_level", 0)))
    c.base = b
    # BG35 is static in the sheet: AND(SL owned, Spotlight Missiles lab at start > 0)
    c.bg35_static = L("Spotlight Missiles") > 0
    c.memo = {}
    c.memo_a = {}
    c.keys_a = KEYS_A
    return c


# --------------------------------------------------------------------------
# the objective

# vars read by part A of edamage() (bullets / base damage); test_damage checks this list
KEYS_A = ['assist:armor_sub', 'assist:cannon_bonus', 'assist:cannon_sub', 'lab:Assist Module Bonus - Cannon', 'lab:Assist Module Substats - Armor', 'lab:Assist Module Substats - Cannon', 'lab:Attack Speed', 'lab:Attack Speed Mastery', 'lab:Cash Bonus', 'lab:Critical Chance Mastery', 'lab:Critical Factor', 'lab:Damage', 'lab:Damage / Meter', 'lab:Damage Mastery', 'lab:Demon Mode Mastery', 'lab:Dissonant Echo - Attack', 'lab:Improve Trade-off Perks', 'lab:Max Rend Armor Multiplier', 'lab:Primary Module Bonus - Cannon', 'lab:Range', 'lab:Range Mastery', 'lab:Shock Multiplier', 'lab:Standard Perks Bonus', 'lab:Starting Cash', 'lab:Super Crit Chance', 'lab:Super Crit Multi', 'mastery:Attack Speed', 'mastery:Critical Chance', 'mastery:Damage', 'mastery:Demon Mode', 'mastery:Range', 'mod:cannon', 'mod:cannon_assist', 'tier:Amplifying Strike', 'tier:Anti-Cube Portal', 'tier:Astral Deliverance', 'tier:Being Annihilator', 'tier:Dimension Core', 'tier:Infinity Threshold', 'tier:Project Funding', 'vault:Attack Speed', 'vault:Bounce Shot Chance', 'vault:Crit Factor', 'vault:Critical Chance', 'vault:Damage', 'vault:Damage / Meter', 'vault:Multishot Chance', 'vault:Rapid Fire Chance', 'vault:Shockwave Frequency', 'vault:Super Crit Chance', 'vault:Super Crit Mult', 'wsp:Attack Speed', 'wsp:Cash Bonus', 'wsp:Critical Factor', 'wsp:Damage', 'wsp:Damage/Meter', 'wsp:Rend Armor', 'wsp:Super Crit Mult']


def edamage(c: Ctx, v: dict, parts: dict | None = None) -> float:
    """eDamage!FJ for the vars in `v` (missing keys = start values)."""
    g = c.base.copy()
    g.update(v)
    us = uw_stat
    lab = lambda n: g[f"lab:{n}"]
    ws = c.ws
    rel = c.rel
    vl = lambda n: g[f"vault:{n}"]
    disso = c.attack_disso
    cards_on = c.cards_on

    # mastery state (eDamage: card owned mastery; Stone: unlocked by path, level = AX45)
    def mastery(card_name):
        act, lvl, own = c.card(card_name)
        has = g[f"mastery:{card_name}"] >= 1 and cards_on and act
        return has, (lab(f"{card_name} Mastery") if own else c.avg_mastery)

    # unique values: primary + assist (assist tier may be overridden by stone path)
    def uval(e):
        t = g[f"tier:{e}"]
        return c.uprim[e] + (UNIQUE[e][1][t - 1] if t else 0.0)

    has_c, has_a, has_k = c.has_assist["cannon"], c.has_assist["armor"], c.has_assist["core"]
    capC = assist_cap(has_c, g["assist:cannon_sub"], g["lab:Assist Module Substats - Cannon"])
    capA = assist_cap(has_a, g["assist:armor_sub"], g["lab:Assist Module Substats - Armor"])
    capK = assist_cap(has_k, g["assist:core_sub"], g["lab:Assist Module Substats - Core"])
    sc = lambda n: c.sub_c[n] + capC * c.asub_c[n]
    sk = lambda n: c.sub_k[n] + capK * c.asub_k[n]

    ad = uval("Astral Deliverance")
    ba = uval("Being Annihilator")
    amp_s = uval("Amplifying Strike")
    dc = uval("Dimension Core")
    tbcd = uval("Tactical Barrage")
    gc = uval("Galaxy Compressor")
    pf = uval("Project Funding")
    it = uval("Infinity Threshold")
    acp = uval("Anti-Cube Portal")
    sd = uval("Space Displacer")
    has_dc = dc > 0

    bg = {uw: c.uw_owned[uw] and not c.uw_disso for uw in UW_STATS}
    bg["Poison Swamp"] = bg["Poison Swamp"] and c.ps_beta

    # part A (bullets, base damage): independent of UW / core levels; memoized per context
    def _part_a():
        # --- base damage (DN..DW)
        act, lvl, _ = c.card("Damage")
        m_has, m_lvl = mastery("Damage")
        card_dmg = ({1: 1.5, 2: 2, 3: 2.4, 4: 2.8, 5: 3.2, 6: 3.6, 7: 4}[lvl] *
                    (1 + 0.4 * (1 + m_lvl) if m_has else 1)) if (cards_on and act) else 1
        ws_dmg = ws_value("Damage", min(c.W("Damage"), int(6000 + it)))
        berserk = 8.0 if (cards_on and c.card("Berserker")[0]) else 1
        al57 = ws_dmg * berserk * (1 + rel["Damage"]) * (1 + g["vault:Damage"] * 0.05) * (0.5 if c.perk_5050 else 1)
        dm = 1 + 4 * (c.disso_att[1] * ((g["lab:Dissonant Echo - Attack"] + 1) * 0.005) + c.disso_att[0])
        dn = al57 * (1 + 0.02 * g["lab:Damage"]) * (1 + 0.01 * g["wsp:Damage"]) * card_dmg * dm
        do = (1 + 0.15 * float(c.ex["dmg_perk_damage_qty"])) * (1 + g["lab:Standard Perks Bonus"] / 100) if c.perk_dmg else 1
        dp = 1.5 * (1 + 0.01 * g["lab:Improve Trade-off Perks"]) if c.perk_boss else 1
        aj77 = c.L("Chain Lightning Shock") == 1
        dq = (1 + (0.1 + 0.04 * g["lab:Shock Multiplier"]) * (2 * dc if has_dc else 1)) if (bg["Chain Lightning"] and aj77) else 1
        dm_act = c.card("Demon Mode")[0]
        dmm_has, dmm_lvl = mastery("Demon Mode")
        dr = 1 + 0.5 * (1 + dmm_lvl) if dmm_has else 1
        ds = module_bonus(modstat(c.rar["cannon"], g["mod:cannon"], 1), g["lab:Primary Module Bonus - Cannon"], has_c,
                          modstat(c.arar["cannon"], g["mod:cannon_assist"], 1) if c.arar["cannon"] else 1,
                          g["assist:cannon_bonus"], g["lab:Assist Module Bonus - Cannon"])
        dt = shockwave_damage(acp, ws["Shockwave Size"], c.L("Shockwave Size"), ws["Shockwave Frequency"],
                              -g["vault:Shockwave Frequency"], c.sub_a["Shockwave Frequency"] + capA * c.asub_a["Shockwave Frequency"])
        if c.util_disso:
            pf_cash = 80 + 5 * g["lab:Starting Cash"]
        else:
            pf_cash = (c.pf_cash / (1 + c.base["wsp:Cash Bonus"] / 100) * (1 + g["wsp:Cash Bonus"] / 100)
                       / (1 + 0.02 * c.base["lab:Cash Bonus"]) * (1 + 0.02 * g["lab:Cash Bonus"]))
        du = 1 + (pf * math.log10(pf_cash) if pf != 0 else 0)
        dv = 1 + 4 * min(1.0, float(c.ex["dmg_elites_per_wave"]) * amp_s / c.dl7)
        dw = dt * dv if disso else dn * do * dp * dq * dr * ds * dt * du * dv

        # --- crits
        cc_act, cc_lvl, _ = c.card("Critical Chance")
        ccm_has, ccm_lvl = mastery("Critical Chance")
        vcc = g["vault:Critical Chance"] * 0.01
        dx = 0 if disso else crit_chance(ws["Critical Chance"], cards_on and cc_act, cc_lvl, rel["Crit Chance"], vcc,
                                         sc("Critical Chance"), ccm_has, ccm_lvl)
        dy = 1 if disso else ((1.2 + 0.1 * ws["Critical Factor"]) * (1 + 0.03 * g["lab:Critical Factor"]) + sc("Critical Factor")) \
            * (1 + 0.01 * g["wsp:Critical Factor"]) * (1 + rel["Crit Factor"]) * (1 + g["vault:Crit Factor"] * 0.05)
        al69 = 0.002 * ws["Super Critical Chance"] + rel["Super Critical Chance"] + g["vault:Super Crit Chance"] * 0.02
        dz = 0 if disso else al69 + sc("Super Crit Chance") + 0.001 * g["lab:Super Crit Chance"] + \
            (0.01 * (1 + ccm_lvl) if ccm_has else 0) + ba + g.get("_xscc", 0.0)
        ea = 1 if disso else ((1.2 + 0.1 * ws["Super Critical Mult"]) * (1 + 0.02 * g["lab:Super Crit Multi"]) + sc("Super Crit Multi")) \
            * (1 + 0.01 * g["wsp:Super Crit Mult"]) * (1 + rel["Super Critical Mult"]) * (1 + g["vault:Super Crit Mult"] * 0.05) \
            * (1 + 0.01 * (1 + ccm_lvl) if ccm_has else 1)
        eb = critical(dx, dy, dz, ea, 5 if ba else 0)
        ec = uw_critical(dx, dy, dz, ea)

        # --- bullet multipliers
        multi = disso or c.single
        ed = 1 if multi else 1 + (0.005 * ws["Multishot Chance"] + sc("MultiShot Chance") + g["vault:Multishot Chance"] * 0.04) * \
            (2 + ws["Multishot Targets"] + math.floor(sc("Multishot Targets")) - 1)
        bsc = min(1.0, 0.008 * ws["Bounce Shot Chance"] + sc("Bounce Shot Chance") + g["vault:Bounce Shot Chance"] * 0.04)
        bst = 1 + ws["Bounce Shot Targets"] + (2 * float(c.ex["dmg_perk_bounce_qty"]) if c.perk_bounce else 0) + \
            math.floor(sc("Bounce Shot Targets"))
        ee = 1 if multi else bounceshot(bsc, bst, ad)
        ef = 1 if multi else bounceshot(bsc, bst, 0)
        as_act, as_lvl, _ = c.card("Attack Speed")
        asm_has, asm_lvl = mastery("Attack Speed")
        aspd = 1 if disso else aspd_f(ws["Attack Speed"], g["wsp:Attack Speed"], g["lab:Attack Speed"],
                                       cards_on and as_act, as_lvl, sc("Attack Speed"), rel["Attack Speed"],
                                       g["vault:Attack Speed"] * 0.05, asm_has, asm_lvl)
        eg = 1 if disso else rapidfire(0.004 * ws["Rapid Fire Chance"] + sc("Rapid Fire Chance") + g["vault:Rapid Fire Chance"] * 0.04,
                                       0.6 + 0.05 * ws["Rapid Fire Duration"] + sc("Rapid Fire Duration"),
                                       aspd, c.fps, c.gspeed, c.lss)
        s = bullet_per_second(aspd)
        eh = s if c.lss else min(s, c.fps / game_speed(c.gspeed))
        r_act, r_lvl, _ = c.card("Range")
        ei = 30 if disso else fudds_range((30 + 0.5 * ws["Range"]) * (1.1 + 0.05 * r_lvl if (cards_on and r_act) else 1) *
                                          (1 + 0.02 * g["lab:Range"]) + sc("Attack Range"))
        rm_has, rm_lvl = mastery("Range")
        ej = 0 if disso else (ws_dpm(ws["Damage / Meter"]) * (1 + 0.02 * g["lab:Damage / Meter"]) + sc("Damage / Meter")) * \
            (1 + 0.01 * g["wsp:Damage/Meter"]) * (1 + rel["Damage / Meter"]) * (1 + g["vault:Damage / Meter"] * 0.05) * \
            (1 + 0.2 * (1 + rm_lvl) if rm_has else 1)
        ek = 1 if disso else 1 + ei * ej * c.dpm_range
        en = 1 if disso else ((8 + sc("Max Rend Armor Multi") + 0.25 * g["lab:Max Rend Armor Multiplier"]) *
                              (1 + 0.01 * g["wsp:Rend Armor"]) if c.rend else 1)

        # amplify bot coverage (BB66) depends on the current tower range (AK61 = EI)
        rr = ei
        bot_radius = bot_range(rr, c.amp_range) * 0.5
        roam = 1.3 * math.sqrt(rr / 10) * 10
        bb66 = min(1.0, c.amp_dur / c.amp_cd) * min(1.0, (bot_radius / roam) ** 2)
        bb67 = 1 + bb66 * (c.bb65 * c.bb63 - 1)
        bb68 = 1 + bb66 * (c.bb65 * c.bb64 - 1)
        bb69 = 1 + bb66 * (c.bb65 - 1)
        return (dw, du, dx, dy, dz, ea, eb, ec, ed, ee, ef, eg, eh, ei, ej, ek, en, bb66, bb67, bb68, bb69, dn, do, dp, dq, dr, ds, dt, dv)

    key_a = tuple([g[k] for k in c.keys_a]) + (g.get("_xscc", 0.0),)
    pa = c.memo_a.get(key_a)
    if pa is None:
        if len(c.memo_a) > 20000:
            c.memo_a.clear()
        pa = c.memo_a[key_a] = _part_a()
    (dw, du, dx, dy, dz, ea, eb, ec, ed, ee, ef, eg, eh, ei, ej, ek, en, bb66, bb67, bb68, bb69, dn, do, dp, dq, dr, ds, dt, dv) = pa


    # UW values
    sl_q = us("Spotlight", "Quantity", g["uw:Spotlight:Quantity"]) if bg["Spotlight"] else ""
    sl_a = us("Spotlight", "Angle", g["uw:Spotlight:Angle"]) + sk("Spotlight - Angle")

    st_act, st_lvl, _ = c.card("Super Tower")
    stm_has, stm_lvl = mastery("Super Tower")
    stb = st_bonus(st_lvl, g["lab:Super Tower Bonus"])
    stcd = 45 - 3 * ((1 + stm_lvl) if stm_has else 0)
    st_card = cards_on and st_act
    if st_card:
        st_slb = 1 + 0.35 * (stb - 1) if stm_has else 1
        slc_st = sl_coverage(_n(sl_q), sl_a) if bg["Spotlight"] else 0
        el = 1 + (15 * (stb * (1 + (st_slb - 1) * slc_st) - 1)) / stcd
    else:
        el = 1
    em = 1 + (15 * (0.35 * stb - 1)) / stcd if (st_card and stm_has) else 1
    eo = ed * ee * eh * eg * ek * el * en * bb67

    ep = 1 + 4 * (c.disso_uw[1] * ((g["lab:Dissonant Echo - Ultimate Weapons"] + 1) * 0.005) + c.disso_uw[0])
    rpc_act, rpc_lvl, _ = c.card("Recovery Package Chance")
    al72 = 0.06 + 0.004 * ws["Package Chance"] + ((0.12 + 0.03 * rpc_lvl) if (cards_on and rpc_act) else 0) + \
        c.sub_g["Package Chance"] + c.asub_g["Package Chance"] * c.gen_cap
    wd = al72 + 0.002 * c.L("Recovery Package Chance")
    wdb = (wd * (c.ax42 - 1) + 1) / c.ax42 if (c.L("Package After Boss") == 1 and c.ax42) else wd
    ptg = -(gc * wdb) if gc else 0
    eq = 1 - ptg / (c.dl7 + ptg)

    sl_lr_raw = us("Spotlight", "Light Range", g["uw:Spotlight:Light Range"])
    sl_lr = 1 + (sl_lr_raw * (ek - 1) if isnum(sl_lr_raw) else 0)
    slb = (us("Spotlight", "Multiplier", g["uw:Spotlight:Multiplier"]) + sk("Spotlight - Bonus")) * (1 + rel["Ultimate Damage"]) * \
        (1 + g["vault:Ultimate Damage"] * 0.05) * (1 + g["vault:Spotlight Bonus"] * 0.05) * (1.5 if c.perk_sl else 1) * sl_lr * ep
    er = 1 + (slb - 1) * sl_coverage(_n(sl_q), sl_a) if bg["Spotlight"] else 1

    if bg["Death Wave"]:
        dwb = (us("Death Wave", "Damage", g["uw:Death Wave:Damage"]) + sk("Death Wave - Damage")) * (1 + g["vault:Death Wave Damage"] * 0.05)
        dwq = math.floor(us("Death Wave", "Quantity", g["uw:Death Wave:Quantity"]) + sk("Death Wave - Quantity") + (1 if c.perk_dw else 0))
        dwc = (us("Death Wave", "Cooldown", g["uw:Death Wave:Cooldown"]) + sk("Death Wave - Cooldown")) * eq
        kw = us("Death Wave", "Kill Wall", g["uw:Death Wave:Kill Wall"])
        es = dwb / dwc * dwq * (5 + g["lab:Death Wave Damage Amplifier"] * 1.5) * (kw if isnum(kw) else 1) * bb68
    else:
        es = 0.0

    if bg["Chain Lightning"]:
        clb = (us("Chain Lightning", "Damage", g["uw:Chain Lightning:Damage"]) + sk("Chain Lightning - Damage")) * (2 if c.perk_cl else 1) * \
            (1 + g["vault:Chain Lightning Damage"] * 0.05)
        clq = 1 if c.single else math.floor(us("Chain Lightning", "Quantity", g["uw:Chain Lightning:Quantity"]) + sk("Chain Lightning - Quantity")) + \
            (0.6 if has_dc else 0)
        clc = us("Chain Lightning", "Chance", g["uw:Chain Lightning:Chance"]) + sk("Chain Lightning - Chance")
        et = (1 - bb66) * cl_dps(clb, clq, clc, eh, eg, ed, ef, c.gspeed, c.fps, c.lss) + \
            bb66 * c.bb65 * cl_dps(clb, clq, clc, eh * c.bb63, eg, ed, ef, c.gspeed, c.fps, c.lss)
    else:
        et = 0.0

    aoe_act, aoe_lvl, _ = c.card("Area of Effect")
    aoe_has = aoe_act  # AX67 = card in preset
    cs = g["lab:Missile Amplifier"]
    hits = float(c.ex["dmg_sm_hits"])
    ew = sm_heatup(cs, tbcd, hits)
    ex_ = sm_heatup(cs, tbcd, 1 + c.bb64 * (hits - 1)) / ew if ew else 1
    ey = 1 + bb66 * (c.bb65 * c.bb64 * ex_ - 1)
    ez = 1 + bb66 * (c.bb65 * ex_ - 1)
    smb = (us("Smart Missiles", "Damage", g["uw:Smart Missiles:Damage"]) + sk("Smart Missiles - Damage")) * (1 + g["vault:Smart Missile Damage"] * 0.05)
    if bg["Smart Missiles"]:
        smq = math.floor(us("Smart Missiles", "Quantity", g["uw:Smart Missiles:Quantity"]) + sk("Smart Missiles - Quantity") + (4 if c.perk_sm else 0))
        smc = (us("Smart Missiles", "Cooldown", g["uw:Smart Missiles:Cooldown"]) + sk("Smart Missiles - Cooldown")) * eq
        cf_t = us("Smart Missiles", "Cover Fire", g["uw:Smart Missiles:Cover Fire"])
        smcf = smb / cf_t if isnum(cf_t) else 0
        _sm = sm_dps(smb, smq, smc, smcf, ew, c.dl79, tbcd, aoe_has, aoe_lvl)
        _tb = 0 if tbcd <= 0 else sm_dps(smb, smq, tbcd, smcf, ew, c.dl79, tbcd, aoe_has, aoe_lvl)
        eu = (_sm + _tb) * ey
    else:
        eu = 0.0
    # SLM: BG35 is evaluated once at start in the sheet (Spotlight Missiles lab > 0)
    if bg["Spotlight"] and c.bg35_static:
        smb2 = ((us("Smart Missiles", "Damage", g["uw:Smart Missiles:Damage"]) if bg["Smart Missiles"] else 10) + sk("Smart Missiles - Damage")) * \
            (1 + g["vault:Smart Missile Damage"] * 0.05)
        ev = ew * c.dl79 * (2 if tbcd else 1) * smb2 * slb / (20 - g["lab:Spotlight Missiles"]) * \
            aoe_boost(aoe_has, aoe_lvl) * ez
    else:
        ev = 0.0

    if bg["Poison Swamp"]:
        dcr = us("Poison Swamp", "Death Creep", g["uw:Poison Swamp:Death Creep"])
        fb = heatup(1 + (0.5 if dcr == "Locked" else _n(dcr)), max(1, float(c.ex["dmg_ps_ticks"])))
        psd = (us("Poison Swamp", "Damage", g["uw:Poison Swamp:Damage"]) + sk("Poison Swamp - Damage")) * (1 + g["vault:Swamp Damage"] * 0.05)
        psr = 1 + (en - 1) * g["lab:Swamp Rend"] * 0.03
        fa = psd * (us("Poison Swamp", "Duration", g["uw:Poison Swamp:Duration"]) / us("Poison Swamp", "Cooldown", g["uw:Poison Swamp:Cooldown"])) * fb * c.dl80 * psr * \
            aoe_boost(aoe_has, aoe_lvl) * bb69
    else:
        fa = 0.0

    if bg["Inner Land Mines"]:
        lmc = 0.006 * ws["Land Mine Chance"] + c.sub_a["Land Mine Chance"] + capA * c.asub_a["Land Mine Chance"]
        cj = 5 * g["lab:Inner Land Mine - Chrono Jump"]
        ilmd = (us("Inner Land Mines", "Damage", g["uw:Inner Land Mines:Damage"]) + sk("Inner Land Mines - Damage")) * (1 + g["vault:Inner Land Mine Damage"] * 0.05)
        ilmq = math.floor(us("Inner Land Mines", "Quantity", g["uw:Inner Land Mines:Quantity"]) + sk("Inner Land Mines - Quantity") + (6 if c.perk_ilm else 0))
        mps = ilmq / max(float(c.ex["dmg_ilm_min_cd"]),
                         us("Inner Land Mines", "Cooldown", g["uw:Inner Land Mines:Cooldown"]) + sk("Inner Land Mines - Cooldown")) + c.dl10 * lmc * sd
        fd = heatup(1, float(c.ex["dmg_ilm_hits"]))
        cm = us("Inner Land Mines", "Charged Mines", g["uw:Inner Land Mines:Charged Mines"])
        fc = ilmd * mps * (1 + cj * fd * (cm if isnum(cm) else 0)) * c.dl81 * aoe_boost(aoe_has, aoe_lvl) * bb68
    else:
        fc = 0.0

    fe = module_bonus(modstat(c.rar["core"], g["mod:core"], 4), g["lab:Primary Module Bonus - Core"], has_k,
                      modstat(c.arar["core"], g["mod:core_assist"], 4) if c.arar["core"] else 1,
                      g["assist:core_bonus"], g["lab:Assist Module Bonus - Core"])
    uc_act, uc_lvl, _ = c.card("Ultimate Crit")
    ucm_has, ucm_lvl = mastery("Ultimate Crit")
    au62 = math.floor(200 / 3 + uc_lvl * 100 / 3) / 10000
    card_uc = 1 + (au62 + (0.0033 * (1 + ucm_lvl) if ucm_has else 0)) * (dy - 1) if (cards_on and uc_act) else 1
    dl6 = (1 + rel["Ultimate Damage"]) * (1 + g["vault:Ultimate Damage"] * 0.05)
    uw_add = dl6 * fe * ep
    # EP_UW_TOTAL_DAMAGE: the Super Tower UW bonus (EM) is applied twice -- sheet quirk, kept.
    ff = uw_add * ((es + eu + et + fa + fc) * er * em + ev) * card_uc * em

    cf_on = bool(c.ex["dmg_cf_slow"]) and c.uw_owned["Chrono Field"] and not c.uw_disso
    # FG: the sheet uses '_IDS'!BV5 + DA/100 as the core assist cap (equal to EPG_ASSIST_SUB_CAP).
    fg = 1 / (1 - min(0.9, us("Chrono Field", "Speed Reduction", g["uw:Chrono Field:Speed Reduction"]) + sk("Chrono Field - Speed Reduction"))) if cf_on else 1
    cl_ = us("Chrono Field", "Chrono Loop", g["uw:Chrono Field:Chrono Loop"])
    fh = 1 / (1 - cl_) if (cf_on and isnum(cl_)) else 1
    fi = fg * fh
    fj = dw * (eb * eo * er + ff * ec) * fi
    if parts is not None:
        parts.update(dict(DN=dn, DO=do, DP=dp, DQ=dq, DR=dr, DS=ds, DT=dt, DU=du, DV=dv, DW=dw, DX=dx, DY=dy,
                          DZ=dz, EA=ea, EB=eb, EC=ec, ED=ed, EE=ee, EG=eg, EH=eh, EI=ei, EJ=ej, EK=ek, EL=el,
                          EM=em, EN=en, EO=eo, EP=ep, EQ=eq, ER=er, ES=es, ET=et, EU=eu, EV=ev, FA=fa, FC=fc,
                          FE=fe, FF=ff, FI=fi, FJ=fj))
    return fj


def edamage_memo(c: Ctx, v: dict) -> float:
    """edamage() with a per-context memo (lookahead candidates and the engine
    evaluate the same level sets several times)."""
    key = tuple(sorted(v.items()))
    memo = c.memo
    r = memo.get(key)
    if r is None:
        if len(memo) > 20000:
            memo.clear()
        r = memo[key] = edamage(c, v)
    return r


# --------------------------------------------------------------------------
# costs

def lab_cost_coins(c: Ctx, name: str, level: int) -> float | None:
    v = gd.lab_cost(name, level + 1)
    return None if v is None else v * (1 - c.lab_coin_disc)


def lab_duration_s(c: Ctx, name: str, level: int) -> float | None:
    """Adjusted duration (seconds, before the user's speed-up) of level+1."""
    v = gd.lab_duration(name, level + 1)
    return None if v is None else v / c.lab_speed_total


def wsp_cost(c: Ctx, name: str, level: int) -> float | None:
    raw = wsp_cost_raw(name, level)
    if raw is None:
        return None
    grp = _wsp_col(name)
    lab = ("Enhancement Attack - Coin Discount" if grp <= 13 else
           "Enhancement Defense - Coin Discount" if grp <= 19 else "Enhancement Utility - Coin Discount")
    return raw * c.wsp_disc_vault * (1 - 0.003 * c.L(lab))


def wsp_spent(c: Ctx, levels: dict) -> float:
    """eDamage!GP: WS+ coins spent on the attack enhancements (cumulative)."""
    tot = 0.0
    for n in ("Damage", "Rend Armor", "Critical Factor", "Damage/Meter", "Super Crit Mult", "Attack Speed"):
        tot += wsp_cum_raw(n, int(levels.get(f"wsp:{n}", c.base[f"wsp:{n}"])))
    return tot * c.wsp_disc_vault


def best_roi_over_next_levels(cur, highest, cost_to_reach, gain):
    """EPP_BEST_ROI_OVER_NEXT_LEVELS; returns (best_roi, target) or (None, None)."""
    last = min(highest, len(cost_to_reach))
    best, bt = None, None
    for t in range(cur + 1, last + 1):
        dc = cost_to_reach[t - 1] - cost_to_reach[cur - 1]
        if dc <= 0:
            continue
        roi = gain(t) / dc
        if best is None or roi > best:
            best, bt = roi, t
    if best is None or best <= 0:
        return None, None
    return best, bt
