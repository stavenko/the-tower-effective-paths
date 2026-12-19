"""Shared formulas and player inputs of the eHP sheets (eHP, eHP Stone,
eHP Keys, eRegen) of the "Effective Paths" spreadsheet.

Every function here is a 1:1 port of a named LAMBDA function or of a sheet
cell (cell references in comments). Player inputs are read from PlayerState
following the conventions of app/player.py; the few extra keys this tab
needs are documented in `HpInputs.from_player`.
"""
from __future__ import annotations

import math
from dataclasses import dataclass, field
from functools import lru_cache

from .. import game_data as gd
from ..player import PlayerState

# --------------------------------------------------------------- helpers


def sheets_round(x: float, digits: int = 0) -> float:
    """ROUND of Google Sheets (half away from zero)."""
    m = 10 ** digits
    return math.copysign(math.floor(abs(x) * m + 0.5) / m, x)


def _num(v, default=0.0) -> float:
    if isinstance(v, bool):
        return float(v)
    if isinstance(v, (int, float)):
        return float(v)
    try:
        return float(str(v).strip()[:2]) if v not in (None, "") else default
    except ValueError:
        return default


# --------------------------------------------------------------- game tables

def lab_cost_adj(name: str, lvl: int, labs_coin_discount: int) -> float | None:
    """LABCOST_SINGLE_ADJUSTED(name, lvl): coins for level lvl+1."""
    c = gd.lab_cost(name, max(1, lvl + 1))
    if c is None:
        return None
    return c * (1 - labs_coin_discount * 0.003)


def lab_duration_adj(name: str, lvl1: int, lab_speed_total: float) -> float | None:
    """LABDURATION_SINGLE_ADJUSTED(name, lvl1) in seconds (level lvl1)."""
    d = gd.lab_duration(name, lvl1)
    if d is None:
        return None
    return d / lab_speed_total


@lru_cache(maxsize=None)
def _ws_cols() -> dict[str, int]:
    hdr = gd.sheet("DVT_Workshop")[0]
    return {str(hdr[i]): i for i in range(1, 7) if hdr[i]}


@lru_cache(maxsize=None)
def _wsp_cols() -> dict[str, int]:
    hdr = gd.sheet("DVT_Workshop")[0]
    return {str(hdr[i]): i for i in range(8, 26) if hdr[i]}


_WS_FORMULAS = {
    "Defense %": lambda l: 0.005 * l,
    "Wall Health": lambda l: 0.20 + 0.001 * l,
    "Max Recovery": lambda l: 1.5 + 0.03 * l,
}


def ws_value(stat: str, lvl: int) -> float:
    """DVT_WS_VALUE for the stats used by the eHP sheets."""
    cols = _ws_cols()
    if stat in cols:
        rows = gd.sheet("DVT_Workshop")
        r = int(lvl) + 1
        if r >= len(rows):
            r = len(rows) - 1
        return _num(rows[r][cols[stat]])
    f = _WS_FORMULAS.get(stat)
    return f(lvl) if f else 0.0


def wsp_cost_raw(name: str, level: int) -> float | None:
    """INDEX(DVT_Workshop!$I$3:$Z$602, level, col): price of WS+ level `level`."""
    if level < 1 or level > 600:
        return None
    rows = gd.sheet("DVT_Workshop")
    v = rows[level + 1][_wsp_cols()[name]]
    return _num(v, None) if v is not None else None


def _wsp_group(name: str) -> str:
    c = _wsp_cols()[name]
    return "Attack" if c <= 13 else ("Defense" if c <= 19 else "Utility")


def wsp_cost_adj(name: str, level: int, inp: "HpInputs") -> float | None:
    """WSPCOST_SINGLE_ADJUSTED(name, level)."""
    raw = wsp_cost_raw(name, level)
    if raw is None:
        return None
    lab = inp.labs.get(f"Enhancement {_wsp_group(name)} - Coin Discount", 0)
    return raw * (1 - inp.vault_enh_discount * 0.025) * (1 - 0.003 * lab)


@lru_cache(maxsize=None)
def _wsp_cumsum(name: str) -> list[float]:
    out = [0.0]
    for lvl in range(1, 601):
        out.append(out[-1] + (wsp_cost_raw(name, lvl) or 0.0))
    return out


def wsp_cost_cumulative(name: str, level: int, inp: "HpInputs") -> float:
    """WSPCOST_SINGLE_ADJUSTED_CUMULATIVE(name, level) = sum of levels 1..level-1
    (row 2 = level 0) times the Vault discount only."""
    cs = _wsp_cumsum(name)
    k = max(0, min(level - 1, 600))
    return cs[k] * (1 - inp.vault_enh_discount * 0.025)


@lru_cache(maxsize=None)
def _vault_rows() -> dict[str, list]:
    return {str(r[0]): r for r in gd.sheet("DVT_VAULT")[1:100] if r and r[0]}


def vault_max_level(name: str) -> int:
    return int(_num(_vault_rows()[name][1]))


def vault_cost(name: str, level: int) -> float | None:
    """DVT_VAULT_COST(name, level): keys for level `level` (capped at max)."""
    row = _vault_rows()[name]
    lvl = min(level, vault_max_level(name))
    if lvl < 1 or 1 + lvl >= len(row):
        return None
    v = row[1 + lvl]
    return _num(v, None) if v is not None else None


@lru_cache(maxsize=None)
def _uw_col(uw: str, stat: str) -> int:
    rows = gd.sheet("DVT_UWs")
    c0 = rows[0].index(uw)
    for off in range(8):
        if str(rows[1][c0 + off]).strip() == stat:
            return c0 + off
    raise KeyError(stat)


def uw_stat(uw: str, stat: str, level: int):
    """DVT_UW_STAT (row 4 = level 0)."""
    rows = gd.sheet("DVT_UWs")
    r = 3 + int(level)
    if r >= len(rows):
        return None
    v = rows[r][_uw_col(uw, stat)]
    return v if isinstance(v, (int, float)) else None


def uw_cost(uw: str, stat: str, level: int):
    """DVT_UW_COST: stones to buy level `level`."""
    rows = gd.sheet("DVT_UWs")
    r = 3 + int(level)
    if r >= len(rows) or level < 0:
        return None
    v = rows[r][_uw_col(uw, stat) + 1]
    return v if isinstance(v, (int, float)) else None


def next_uwp_cost(unlocked_uwp: int, offset: int = 0):
    """EP_NEXT_UWP_COST_OFFSET: INDEX(DVT_UWs!$E$6:$E$15, n+1+offset)."""
    i = unlocked_uwp + 1 + offset
    if i < 1 or i > 10:
        return None
    v = gd.sheet("DVT_UWs")[4 + i][4]
    return v if isinstance(v, (int, float)) else None


# ---- modules

_MOD_COL = {"cannon": 1, "armor": 2, "generator": 3, "core": 4}


@lru_cache(maxsize=None)
def _mod_base() -> dict[str, list]:
    return {str(r[0]): r for r in gd.sheet("DVT_Modules")[2:17] if r and r[0]}


def modstat(slot: str, rarity: str | None, level: int) -> float:
    """MODSTAT_ARMOR (and siblings): module main bonus multiplier."""
    if not rarity or not level or level <= 0:
        return 1.0
    rows = gd.sheet("DVT_Modules")
    col = _MOD_COL[slot]
    first = str(rarity).split(" ")[0]
    base = _num(_mod_base()[first][col])
    tot = 0.0
    for i in range(20, 30):
        step = _num(rows[i][0])
        nxt = _num(rows[i + 1][0])
        inc = _num(rows[i][col])
        if level > nxt:
            k = nxt - step
        elif level < step:
            k = 0
        else:
            k = level - step
        tot += k * inc
    star = 1.0
    if str(rarity).endswith("*"):
        try:
            star = 1 + int(str(rarity)[10]) * 0.04
        except (ValueError, IndexError):
            star = 1.0
    return sheets_round((base + tot) * star + 1, 3)


def module_coin_cost(level: int) -> float | None:
    """INDEX(DVT_Modules!$N$4:$N, level): coins level -> level+1."""
    rows = gd.sheet("DVT_Modules")
    r = level + 2
    if level < 1 or r >= len(rows):
        return None
    v = rows[r][13] if len(rows[r]) > 13 else None
    return _num(v, None) if isinstance(v, (int, float)) else None


_RARITIES = ["Common", "Rare", "Epic", "Legendary", "Mythic", "Ancestral"]


@lru_cache(maxsize=None)
def _substat_table() -> dict[str, list]:
    out = {}
    for r in gd.sheet("DVT_Modules")[2:200]:
        if len(r) > 35 and r[23]:
            out[str(r[23]).strip()] = [r[25 + 2 * i] for i in range(6)]
    return out


def substat_value(name: str, rarity: str) -> float:
    row = _substat_table().get(name)
    if not row:
        return 0.0
    first = str(rarity or "").split(" ")[0].rstrip("+")
    if first not in _RARITIES:
        return 0.0
    v = row[_RARITIES.index(first)]
    return _num(v) if isinstance(v, (int, float)) else 0.0


def max_substats(level: int) -> int:
    """IDS_MOD_SUBSTATS_HELPER: substat slots by module level."""
    for th, n in ((241, 8), (201, 7), (161, 6), (141, 5), (101, 4), (41, 3)):
        if level >= th:
            return n
    return 2


def _rarity_word(r: str | None) -> str:
    """eHP!AS5: first word of the rarity ("Ancestral 3*" -> "Ancestral")."""
    if not r:
        return ""
    return str(r).split(" ")[0].replace("+", "")


# ---- dissonant echo

def ttg_dissonant_boost(tier_pb: float, tiers_pb: list[float], echo_level: int) -> float:
    """TTG_DISSONANT_*_BOOST (all variants have the same body)."""
    w = lambda x: (min(5000.0, _num(x)) / 5000.0) ** 1.75
    cur = w(tier_pb)
    others = sum(w(x) for x in tiers_pb) - cur
    return 1 + 4 * (others * ((echo_level + 1) * 0.005) + cur)


# --------------------------------------------------------------- EPH_* bodies

def eph_health(ws_val, lab_lvl, has_card, card_val, has_mastery, mastery_lvl, wse_lvl,
               has_perk, spb_lvl, has_cto, has_rto, relic_pct, vault_pct, has_dwhp,
               dwhp_lvl, disco):
    card = card_val * (1 + 0.2 * (1 + mastery_lvl) if has_mastery else 1) if has_card else 1
    perk = (1 + 0.2 * 5) * (1 + 0.01 * spb_lvl) if has_perk else 1
    return (ws_val * (1 + 0.03 * lab_lvl) * card * (1 + 0.01 * wse_lvl) * perk
            * (0.3 if has_cto else 1) * (0.4 if has_rto else 1)
            * (1 + relic_pct) * (1 + vault_pct)
            * (5 + 0.25 * dwhp_lvl if has_dwhp else 1) * disco)


def eph_dabs(ws_val, lab_lvl, has_card, card_val, stone_sac, lab_sac, prim_sub, ass_sub,
             wse_lvl, has_perk, spb_lvl, relic_pct, vault_pct):
    sac = (1 + stone_sac + lab_sac) * 0.01
    perk = (1 + 0.15 * 5) * (1 + 0.01 * spb_lvl) if has_perk else 1
    return (ws_val * (1 + 0.03 * lab_lvl) * (card_val if has_card else 1)
            * (1 + prim_sub + ass_sub * sac) * (1 + 0.01 * wse_lvl) * perk
            * (1 + relic_pct) * (1 + vault_pct))


def eph_def_pct(ws_val, lab_lvl, has_card, card_val, has_mastery, mastery_lvl, stone_sac,
                lab_sac, prim_sub, ass_sub, has_perk, spb_lvl, relic_pct, vault_pct):
    card = (card_val + (0.007 * (1 + mastery_lvl) if has_mastery else 0)) if has_card else 0
    sac = (1 + stone_sac + lab_sac) * 0.01
    perk = 0.04 * 5 * (1 + 0.01 * spb_lvl) if has_perk else 0
    return min(0.98, ws_val + 0.002 * lab_lvl + card + prim_sub + ass_sub * sac
               + perk + relic_pct + vault_pct)


def eph_wall_health(ws_val, lab_lvl, stone_sac, lab_sac, prim_sub, ass_sub, wse_lvl,
                    prim_effect, ass_effect, fort_lvl):
    sac = (1 + stone_sac + lab_sac) * 0.01
    sf = prim_effect + ass_effect if prim_effect + ass_effect != 0 else 1
    return (ws_val + 0.02 * lab_lvl + prim_sub + ass_sub * sac) * (1 + 0.01 * wse_lvl) * sf \
        * (1 + 0.2 * fort_lvl)


def eph_max_rcvr(ws_val, lab_lvl, stone_sac, lab_sac, prim_sub, ass_sub, wse_lvl, vault_pct):
    sac = (1 + stone_sac + lab_sac) * 0.01
    return (ws_val + 0.01 * lab_lvl + prim_sub + ass_sub * sac) * (1 + 0.01 * wse_lvl) \
        * (1 + vault_pct)


def eph_regen(ws_val, lab_lvl, has_card, card_val, has_mastery, mastery_lvl, stone_sac,
              lab_sac, prim_sub, ass_sub, wse_lvl, has_perk, spb_lvl, has_rgnto, has_rto,
              ito_lvl, relic_pct, vault_pct, has_swm, swm_lvl):
    card = card_val * (1 + 0.4 * (1 + mastery_lvl) if has_mastery else 1) if has_card else 1
    sac = (1 + stone_sac + lab_sac) * 0.01
    perk = (1 + 0.75 * 5) * (1 + 0.01 * spb_lvl) if has_perk else 1
    return (ws_val * (1 + 0.03 * lab_lvl) * card * (1 + prim_sub + ass_sub * sac)
            * (1 + 0.01 * wse_lvl) * perk * (0.1 if has_rgnto else 1)
            * (8 * (1 + 0.01 * ito_lvl) if has_rto else 1)
            * (1 + relic_pct) * (1 + vault_pct) * (1 + 0.9 * (1 + swm_lvl) if has_swm else 1))


def eph_wall_regen(lab_lvl, prim_effect, ass_effect):
    sf = prim_effect + ass_effect if prim_effect + ass_effect != 0 else 1
    return 0.10 * lab_lvl * sf


def eph_ehp(health, module, dabs, wall, package, trade_off, damage_reduction):
    side = wall + package if wall + package > 1 else 1
    return (health * module * side + dabs) * damage_reduction * trade_off


def epg_module_bonus(prim_bonus, prim_lab, has_ass, ass_bonus, stone_bac, lab_bac):
    return ((prim_bonus - 1) * (1 + prim_lab / 100) + 1) * \
        (((ass_bonus - 1) * (1 + stone_bac + lab_bac) * 0.01) + 1 if has_ass else 1)


def eph_armor(prim_bonus, has_ass, ass_bonus, stone_bac, lab_bac):
    return prim_bonus * (((ass_bonus - 1) * (1 + stone_bac + lab_bac) * 0.01) + 1 if has_ass else 1)


def epg_assist_sub_cap(has_assist, stone_cap, lab_cap):
    return (1 + stone_cap + lab_cap) / 100 if has_assist else 0.0


def eph_uw_dome_block(block, amp, cooldown, preserved, hit_interval):
    stacks = preserved + (hit_interval / cooldown if hit_interval > 0 else 0)
    return min(0.9999, 1 - (1 - block) * (1 - amp) ** stacks)


def dome_multiplier(inp: "HpInputs", block_lvl, amp_lvl, cd_lvl, pres_lvl, factor) -> float:
    """1/(1-EPH_UW_DOME_BLOCK(...)) with core substats AS + AU*factor."""
    block = min(0.85, _num(uw_stat("The Dome", "Block", block_lvl)) + inp.core_sub[0] + inp.core_ass_sub[0] * factor)
    amp = _num(uw_stat("The Dome", "Amplification", amp_lvl)) + inp.core_sub[1] + inp.core_ass_sub[1] * factor
    cd = max(1.0, (_num(uw_stat("The Dome", "Cooldown", cd_lvl)) + inp.core_sub[2] + inp.core_ass_sub[2] * factor)
             * (1 - (0.2 if inp.perk_dome_cd else 0)))
    pres = uw_stat("The Dome", "Preservation", max(pres_lvl, 0))
    if not isinstance(pres, (int, float)):
        pres = _num(uw_stat("The Dome", "Preservation", 0))
    return 1 / (1 - eph_uw_dome_block(block, amp, cd, pres, inp.dome_hit_interval))


def level_exceeds(new_level: int, target, maximum) -> bool:
    """EPG_LEVEL_CHECK(new, target, max): new > (target if set else max)."""
    lim = target if target not in (None, "") else maximum
    return new_level > lim


# --------------------------------------------------------------- inputs

LAB_MAX = {  # eHP!BK5:BK27
    "Dissonant Echo - Defense": 20, "Health": 100, "Health Regen": 100,
    "Defense Absolute": 100, "Defense %": 50, "Wall Health": 50, "Wall Regen": 30,
    "Wall Fortification": 60, "Recovery Package Max": 20, "Standard Perks Bonus": 25,
    "Improve Trade-off Perks": 10, "Chrono Field Reduction %": 30, "Death Wave Health": 30,
    "Chain Thunder": 30, "Health Mastery": 9, "Health Regen Mastery": 9,
    "Extra Defense Mastery": 9, "Second Wind Mastery": 9,
    "Assist Module Substats - Armor": 30, "Assist Module Substats - Generator": 30,
    "Assist Module Bonus - Armor": 30, "Primary Module Bonus - Armor": 30,
    "Assist Module Substats - Core": 30,
}
WSP_MAX = 600

PERK_NAMES = {
    "max_health": "Max Health", "regen": "Health Regen", "def_pct": "Defense %",
    "dabs": "Defense Absolute", "ito_dmg": "- Enemies Damage / - Damage",
    "ito_hp": "- Enemies Health / - Regen and Lifesteal", "cto": "Coins / - Health",
    "rto": "Health Regen / - Health", "dome_cd": "The Dome Cooldown",
}


def _level_limit(v) -> int:
    """EPG_MODULE_LEVEL_LIMIT: "All" -> 300, "None" -> 0, "N ..." -> N."""
    if isinstance(v, (int, float)) and not isinstance(v, bool):
        return int(v)
    raw = str(v or "").split(" ")[0].lower()
    if raw == "all":
        return 300
    if raw == "none":
        return 0
    try:
        return int(float(raw))
    except ValueError:
        return 0


@dataclass
class ModuleIn:
    rarity: str = ""
    level: int = 0
    name: str = ""
    subs: dict = field(default_factory=dict)        # substat name -> value
    has_assist: bool = False                        # _IDS!BL2 etc. (assist slot unlocked)
    assist_name: str = ""
    assist_rarity: str = ""
    assist_level: int = 0
    assist_subs: dict = field(default_factory=dict)
    assist_bonus_stone: int = 0                     # eHP!BQ22 (stone level)
    assist_substat_stone: int = 0                   # eHP!BQ23 / BQ25 / BQ27
    assist_rarity_cap: str = "Epic"                 # _IDS!BL3


def _subs_dict(lst, level) -> dict:
    out = {}
    for s in (lst or [])[:max_substats(level)]:
        if not isinstance(s, dict) or not s.get("name"):
            continue
        name = str(s["name"]).strip()
        v = s.get("value")
        out[name] = _num(v) if v is not None else substat_value(name, s.get("rarity", ""))
    return out


def _module_in(d: dict | None) -> ModuleIn:
    if not d:
        return ModuleIn()
    lvl = int(_num(d.get("level", 0)))
    a = d.get("assist") or {}
    alvl = int(_num(a.get("level", 0))) if a else 0
    return ModuleIn(
        rarity=str(d.get("rarity") or ""), level=lvl, name=str(d.get("name") or ""),
        subs=_subs_dict(d.get("substats"), lvl),
        has_assist=bool(d.get("assist_unlocked", bool(a))) and bool(a),
        assist_name=str(a.get("name") or "") if a else "",
        assist_rarity=str(a.get("rarity") or "") if a else "",
        assist_level=alvl, assist_subs=_subs_dict(a.get("substats"), alvl) if a else {},
        assist_bonus_stone=int(_num(d.get("assist_bonus_stone", 0))),
        assist_substat_stone=int(_num(d.get("assist_substat_stone", 0))),
        assist_rarity_cap=str(d.get("assist_rarity_cap") or "Epic"),
    )


_UNIQUE_VALUES = {
    "Sharp Fortitude": (1.25, 1.5, 2, 2.5),
    "Infinity Threshold": (1000, 2000, 3000, 4000),
}
_UNIQUE_RAR = ["Epic", "Legendary", "Mythic", "Ancestral"]


def _unique_prim(mod: ModuleIn, effect: str) -> float:
    """eHP!AS6 / AS13."""
    if effect.lower() not in mod.name.lower():
        return 0.0
    for i, r in enumerate(_UNIQUE_RAR):
        if r in mod.rarity:
            return _UNIQUE_VALUES[effect][i]
    return 0.0


def _unique_assist(mod: ModuleIn, effect: str) -> float:
    """eHP!AX6 / AX13: assist unique effect, capped by the assist rarity cap."""
    if not mod.assist_name or effect.lower() not in mod.assist_name.lower():
        return 0.0
    rv = next((i for i, r in enumerate(_UNIQUE_RAR) if r in mod.assist_rarity), None)
    cap = _UNIQUE_RAR.index(mod.assist_rarity_cap) if mod.assist_rarity_cap in _UNIQUE_RAR else None
    if rv is None or cap is None:
        return 0.0
    return _UNIQUE_VALUES[effect][min(rv, cap)]


@dataclass
class HpInputs:
    """Everything of the eHP sheets that does not change along a path."""
    labs: dict
    targets: dict
    ignore_targets: bool
    # flags (eHP!AR27..AR33)
    wall: bool
    recovery: bool
    chain_thunder: bool
    chrono: bool
    dw_owned: bool
    dome_owned: bool
    # perks / cards
    perks_on: bool
    perk: dict
    cards_on: bool
    card: dict          # name -> (in_preset, value, mastery_owned)
    compare_mastery: int
    # workshop / ws+ / relic / vault
    ws: dict            # Health, Health Regen, Defense Absolute, Defense %, Wall Health, Max Recovery
    wsp: dict           # WS+ levels: Health, Health Regen, Defense Absolute, Wall Health, Recovery Package
    relic: dict
    vault: dict
    vault_enh_discount: int
    wsp_spent_const: float
    we_unlocked: bool
    # modules
    armor: ModuleIn
    gen: ModuleIn
    core: ModuleIn
    sf_prim: float
    sf_ass: float
    it_prim: float
    it_ass: float
    core_sub: tuple
    core_ass_sub: tuple
    core_has_assist: bool
    module_coin_cost_lab: int
    # dome / dissonance / misc
    dome_levels: tuple   # block, amp, cd
    dome_pres: int       # -1 = locked
    dome_hit_interval: float
    perk_dome_cd: bool
    unlocked_uwp: int
    uwp_lookahead: int
    cl_share: float
    enemies: float
    disco_pb: float
    disco_pbs: list
    lab_limit: int
    wsp_limit: int
    cph: float
    lab_speed_total: float
    hide_locked: bool
    tier_pbs: dict

    # ---- small accessors
    def lab(self, name: str) -> int:
        return int(_num(self.labs.get(name, 0)))

    def target(self, name: str):
        if self.ignore_targets:
            return None
        t = self.targets.get(name)
        return None if t in (None, "") else int(_num(t))

    def lab_blocked(self, name: str, new_level: int) -> bool:
        return level_exceeds(new_level, self.target(name), LAB_MAX[name])

    def unlocked(self, lab_name: str) -> bool:
        """IDS_LAB_HAS_UNLOCKED (only used with "Hide Non-unlocked Labs")."""
        for r in gd.sheet("DVT_Laboratory_Unlock")[1:]:
            if r and r[0] == lab_name:
                tier, wave = r[1], r[2] if len(r) > 2 else None
                if not isinstance(tier, (int, float)):
                    return True
                if int(tier) == 0:
                    return True
                pb = _num(self.tier_pbs.get(str(int(tier)), self.tier_pbs.get(int(tier), 0)))
                return pb >= _num(wave)
        return True

    def hidden_locked(self, lab_name: str, level: int) -> bool:
        return self.hide_locked and level == 0 and not self.unlocked(lab_name)

    @staticmethod
    def from_player(p: PlayerState) -> "HpInputs":
        """Read inputs. Keys beyond app/player.py conventions:

        settings.extra (sheet defaults in brackets):
          hp_include_wall [False]            eHP!AR27  Wall Health / Fortification in eHP
          hp_include_recovery [False]        eHP!AR30  Recovery Package Max in eHP
          hp_include_chain_thunder [False]   eHP!AR31
          hp_include_chrono [False]          eHP!AR33
          hp_dome_hit_interval [1]           eHP!BE17  seconds between hits on the Dome
          hp_cl_damage_share [0.01]          eHP!BE18  CL damage share (Chain Thunder cap)
          hp_enemies_attacking [1]           eHP!BE20
          hp_uwp_lookahead [5]               eHP!BE16
          hp_compare_mastery_level [avg]     eHP!BE21
          hp_ignore_lab_targets [False]      eHP!BE14
          hp_hide_locked_labs [False]        eHP!BE11
          hp_cards_enabled [True]            eHP!BE23
          hp_show_labs ["All"], hp_show_enhancements ["All"]  eHP!BE12/BE13
        perks: {"active": [perk names]} or {perk name: bool}; names as in _IDS
          ("Max Health", "Defense %", "- Enemies Damage / - Damage", ...).
        cards[<card>]: level, active, mastery_unlocked (bool); the mastery
          level is the lab "<card> Mastery" (falls back to cards[..]["mastery"]).
        modules[slot]: + assist_unlocked, assist_bonus_stone,
          assist_substat_stone, assist_rarity_cap.
        uws["The Dome"]: unlocked, Block, Amplification, Cooldown (levels);
          uw_plus["The Dome"]: unlocked, Preservation.
        player: farming_tier (int or "Tourney"; falls back to tier),
          dissonance_pbs: {"Defense": [PB tier1, tier2, ...]}, tier_pbs: {tier: wave}.
        """
        s = p.settings
        ex = s.extra or {}
        labs = dict(p.labs or {})
        # mastery levels may be given on the card
        for cname, lab in (("Health", "Health Mastery"), ("Health Regen", "Health Regen Mastery"),
                           ("Extra Defense", "Extra Defense Mastery"),
                           ("Second Wind", "Second Wind Mastery")):
            c = (p.cards or {}).get(cname) or {}
            if lab not in labs and isinstance(c.get("mastery"), (int, float)) \
                    and not isinstance(c.get("mastery"), bool):
                labs[lab] = int(c["mastery"])

        def card_level(name):
            c = (p.cards or {}).get(name) or {}
            lv = c.get("level", 1)
            return 1 if lv in (None, "", "Locked") else int(_num(lv, 1))

        def card_info(name):
            c = (p.cards or {}).get(name) or {}
            return bool(c.get("active", False)), bool(c.get("mastery_unlocked", False))

        pk = p.perks or {}
        active = set(pk.get("active", []) or []) if isinstance(pk.get("active", []), (list, tuple, set)) else set()
        for k, v in pk.items():
            if k != "active" and v is True:
                active.add(k)
        perk = {key: (name in active) for key, name in PERK_NAMES.items()}

        tier = (p.player or {}).get("farming_tier", (p.player or {}).get("tier", 1))
        perks_on = str(tier).strip().lower() not in ("tourney", "tournament")

        cards = {}
        for name, valf in (("Health", lambda l: {1: 1.5, 2: 2, 3: 2.4, 4: 2.8, 5: 3.2, 6: 3.6, 7: 4}.get(l, 1)),
                           ("Health Regen", lambda l: 1.2 + 0.2 * l),
                           ("Extra Defense", lambda l: 0.04 + 0.01 * l),
                           ("Fortress", lambda l: 1.15 + 0.15 * l),
                           ("Second Wind", lambda l: 0)):
            act, mown = card_info(name)
            cards[name] = (act, valf(card_level(name)), mown)

        if ex.get("hp_compare_mastery_level") not in (None, ""):
            cmp_m = int(_num(ex["hp_compare_mastery_level"]))
        else:
            owned = sum(1 for c in (p.cards or {}).values() if isinstance(c, dict) and c.get("mastery_unlocked"))
            tot = sum(_num(v) for k, v in labs.items() if str(k).endswith("Mastery"))
            cmp_m = int(sheets_round(tot / owned)) if owned else 0

        armor = _module_in((p.modules or {}).get("armor"))
        gen = _module_in((p.modules or {}).get("generator"))
        core = _module_in((p.modules or {}).get("core"))
        it_prim = _unique_prim(gen, "Infinity Threshold")
        it_ass = _unique_assist(gen, "Infinity Threshold")
        ws = dict(p.workshop or {})

        def wslvl(name, *alts):
            for n in (name, *alts):
                if n in ws:
                    return int(_num(ws[n]))
            return 0

        cap = 6000 + it_prim + it_ass
        wsv = {
            "Health_level": wslvl("Health"),
            "Health": ws_value("Health", min(wslvl("Health"), cap)),
            "Health Regen": ws_value("Health Regen", min(wslvl("Health Regen"), cap)),
            "Defense Absolute": ws_value("Defense Absolute", wslvl("Defense Absolute")),
            "Defense %": ws_value("Defense %", wslvl("Defense %")),
            "Wall Health": ws_value("Wall Health", wslvl("Wall Health")),
            "Max Recovery": ws_value("Max Recovery", wslvl("Max Recovery", "Max Amount")),
        }
        wspl = {k: int(_num((p.workshop_plus or {}).get(k, (p.workshop_plus or {}).get(k + " +", 0))))
                for k in ("Health", "Health Regen", "Defense Absolute", "Wall Health",
                          "Recovery Package", "Land Mine Damage", "Orb Size")}
        vault = {k: int(_num((p.vault or {}).get(k, 0)))
                 for k in ("Health", "Health Regen", "Defense Absolute", "Defense %", "Max Recovery")}
        venh = int(_num((p.vault or {}).get("Enhancements Discount", 0)))
        relic = {k: _num((p.relics or {}).get(k, 0))
                 for k in ("Health", "Health Regen", "Defense Absolute", "Defense %", "Lab Speed")}

        dome = (p.uws or {}).get("The Dome") or {}
        dome_plus = (p.uw_plus or {}).get("The Dome") or {}
        if dome_plus.get("unlocked") and "Preservation" in dome_plus:
            pres = int(_num(dome_plus.get("Preservation", 0)))
        elif "Preservation" in dome and str(dome.get("Preservation"))[:2] not in ("Lo", ""):
            pres = int(_num(dome.get("Preservation")))
        elif dome_plus.get("unlocked"):
            pres = 0
        else:
            pres = -1
        uwp_unlocked = sum(1 for v in (p.uw_plus or {}).values() if isinstance(v, dict) and v.get("unlocked"))

        core_sub_names = ("The Dome - Block", "The Dome - Amplification", "The Dome - Cooldown")
        core_has_assist = core.has_assist and bool(core.assist_name)
        pl = p.player or {}
        dis = (pl.get("dissonance_pbs") or {}).get("Defense") or []
        if isinstance(dis, dict):
            dis = [dis.get(str(i), dis.get(i, 0)) for i in range(1, 25)]
        dis = [_num(x) for x in list(dis)[:24]] + [0.0] * max(0, 24 - len(dis))
        if perks_on:
            try:
                ti = int(_num(tier))
                disco_pb = dis[ti - 1] if 1 <= ti <= 24 else 0.0
            except (TypeError, ValueError):
                disco_pb = 0.0
        else:
            disco_pb = 0.0

        inp = HpInputs(
            labs=labs, targets=dict(p.lab_targets or {}),
            ignore_targets=bool(ex.get("hp_ignore_lab_targets", False)),
            wall=bool(ex.get("hp_include_wall", False)),
            recovery=bool(ex.get("hp_include_recovery", False)),
            chain_thunder=bool(ex.get("hp_include_chain_thunder", False)),
            chrono=bool(ex.get("hp_include_chrono", False)),
            dw_owned=bool(((p.uws or {}).get("Death Wave") or {}).get("unlocked", False)),
            dome_owned=bool(dome.get("unlocked", False)),
            perks_on=perks_on, perk=perk, cards_on=bool(ex.get("hp_cards_enabled", True)),
            card=cards, compare_mastery=cmp_m,
            ws=wsv, wsp=wspl, relic=relic, vault=vault, vault_enh_discount=venh,
            wsp_spent_const=0.0,
            we_unlocked=int(_num(labs.get("Workshop Enhancements", 0))) >= 1,
            armor=armor, gen=gen, core=core,
            sf_prim=_unique_prim(armor, "Sharp Fortitude"),
            sf_ass=_unique_assist(armor, "Sharp Fortitude"),
            it_prim=it_prim, it_ass=it_ass,
            core_sub=tuple(core.subs.get(n, 0.0) for n in core_sub_names),
            core_ass_sub=tuple(core.assist_subs.get(n, 0.0) for n in core_sub_names) if core_has_assist else (0.0, 0.0, 0.0),
            core_has_assist=core_has_assist,
            module_coin_cost_lab=int(_num(labs.get("Module Coin Cost", 0))),
            dome_levels=tuple(int(_num(str(dome.get(k, 0))[:2] if isinstance(dome.get(k), str) else dome.get(k, 0)))
                              for k in ("Block", "Amplification", "Cooldown")),
            dome_pres=pres,
            dome_hit_interval=_num(ex.get("hp_dome_hit_interval", 1.0)),
            perk_dome_cd=perks_on and perk["dome_cd"],
            unlocked_uwp=uwp_unlocked,
            uwp_lookahead=int(_num(ex.get("hp_uwp_lookahead", 5))),
            cl_share=_num(ex.get("hp_cl_damage_share", 0.01)),
            enemies=_num(ex.get("hp_enemies_attacking", 1.0)),
            disco_pb=disco_pb, disco_pbs=dis[:21],
            lab_limit=_level_limit(ex.get("hp_show_labs", "All")),
            wsp_limit=_level_limit(ex.get("hp_show_enhancements", "All")),
            cph=_num(s.coin_per_hour),
            lab_speed_total=(1 + int(_num(labs.get("Labs Speed", 0))) * 0.02) * (1 + relic["Lab Speed"]),
            hide_locked=bool(ex.get("hp_hide_locked_labs", False)),
            tier_pbs=dict(pl.get("tier_pbs") or {}),
        )
        # eHP!CW35:CW37 - WS+ coins already spent outside this path
        inp.wsp_spent_const = sum(wsp_cost_cumulative(n, inp.wsp[n] + 1, inp)
                                  for n in ("Health Regen", "Land Mine Damage", "Orb Size"))
        return inp

    # ---- derived (eHP!BE.. flags)
    def has_card(self, name: str) -> bool:
        return self.cards_on and self.card[name][0]

    def mastery_on(self, name: str) -> bool:
        """eHP!BE26 / BE28 / BE30: mastery owned, cards on, card in preset."""
        return self.card[name][2] and self.has_card(name)

    def perk_on(self, key: str) -> bool:
        return self.perks_on and self.perk[key]


def lab_step(inp: HpInputs, lab: str, lvl: int, cost_name: str | None = None):
    """Coins/seconds of researching level lvl+1 (LABCOST(lvl), LABDURATION(lvl+1))."""
    name = cost_name or lab
    sec = lab_duration_adj(name, lvl + 1, inp.lab_speed_total)
    coins = lab_cost_adj(name, lvl, inp.lab("Labs Coin Discount"))
    if sec is None:
        return None
    return coins or 0.0, sec


def time_metric(p: PlayerState, coins: float, seconds: float) -> float:
    """Cost in days exactly like the sheet (EPG_LAB_COST / WS+ FarmTime)."""
    s = p.settings
    cpd = s.coin_per_hour * 23.0
    mode = (s.cost_mode or "").upper()
    if seconds <= 0:                       # WS+ and modules: farm time only
        if mode == "DO" or cpd <= 0:
            return 0.0
        return coins / cpd
    dur = seconds / max(s.lab_speedup, 1e-9) / 86400.0
    ft = coins / cpd if cpd > 0 else 0.0
    if ft <= 0:
        return dur
    if mode == "FTO":
        return ft
    if mode == "DO":
        return dur
    if mode == "MAX(D,FT)":
        return max(dur, ft)
    return dur + ft

