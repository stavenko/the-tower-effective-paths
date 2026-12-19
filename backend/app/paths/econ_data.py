"""Game-table helpers used by the eEcon paths (ports of DVT_*/LAB*/WSP* named functions).

All functions read data/game/*.json through app.game_data. Indexing follows the
named-function bodies quoted in docs/analysis/named_functions.md.
"""
from __future__ import annotations

import math
from functools import lru_cache

from ..game_data import lab_cost as _lab_cost, lab_duration as _lab_duration, lab_names, num, sheet


# ------------------------------------------------------------------ helpers

def sheets_round(x: float, digits: int = 0) -> float:
    """ROUND() of Google Sheets: half away from zero."""
    m = 10 ** digits
    return math.copysign(math.floor(abs(x) * m + 0.5) / m, x)


def last_digit(v) -> int:
    """RIGHT(v, 1)+0 as used for 'Unowned Mastery - Reachable Lab level'."""
    try:
        return int(str(int(float(v)))[-1])
    except (TypeError, ValueError):
        return 0


# ------------------------------------------------------------------ labs

@lru_cache(maxsize=None)
def _lab_ci() -> dict[str, str]:
    return {n.lower(): n for n in lab_names()}


def lab_name(name: str) -> str | None:
    """MATCH() in Sheets is case-insensitive ("Death Wave Coin bonus")."""
    return _lab_ci().get(name.strip().lower())


def dvt_lab_cost(name: str, level: int) -> float | None:
    """DVT_LAB_COST(name, level): cost row of level MAX(1, level+1)."""
    n = lab_name(name)
    return _lab_cost(n, max(1, int(level) + 1)) if n else None


def dvt_lab_duration(name: str, level: int) -> float | None:
    """DVT_LAB_DURATION(name, level) in seconds (level >= 1)."""
    n = lab_name(name)
    if not n or level < 1:
        return None
    return _lab_duration(n, int(level))


@lru_cache(maxsize=None)
def lab_cost_column(name: str) -> tuple[float, ...]:
    """Cost column (levels 1..101) of a lab, for EP_LAB_TOTAL_COST."""
    n = lab_name(name)
    if not n:
        return ()
    rows = sheet("DVT_Laboratory")
    header = rows[0]
    c = header.index(n) + 1
    out = []
    for r in range(2, min(len(rows), 103)):
        row = rows[r]
        out.append(num(row[c]) if c < len(row) else 0.0)
    return tuple(out)


def ep_lab_total_cost(dvt_name: str, ids_level: int) -> float:
    """EP_LAB_TOTAL_COST: SUM(cost lvl 1..101) - SUM(cost lvl 1..ids_level+1)."""
    col = lab_cost_column(dvt_name)
    if not col:
        return 0.0
    return sum(col[:101]) - sum(col[: int(ids_level) + 1])


@lru_cache(maxsize=None)
def lab_unlock_rows() -> tuple[tuple, ...]:
    """DVT_Laboratory_Unlock rows A2:C as (name, tier, wave)."""
    rows = sheet("DVT_Laboratory_Unlock")
    return tuple((r[0], r[1] if len(r) > 1 else None, r[2] if len(r) > 2 else None) for r in rows[1:])


def lab_unlock(name: str) -> tuple[int | None, float | None]:
    for n, t, w in lab_unlock_rows():
        if isinstance(n, str) and n.strip().lower() == name.strip().lower():
            try:
                return (int(float(t)) if t not in (None, "") else 0), num(w, 0.0)
            except ValueError:
                return 0, 0.0
    return None, None


# ------------------------------------------------------------------ workshop +

WSP_ATTACK = ("Damage", "Rend Armor", "Critical Factor", "Damage/Meter", "Super Crit Mult", "Attack Speed")
WSP_DEFENSE = ("Health", "Health Regen", "Defense Absolute", "Land Mine Damage", "Wall Health", "Orb Size")
WSP_UTILITY = ("Cash Bonus", "Coin Bonus", "Cells / Kill Bonus", "Free Upgrades", "Recovery Package", "Enemy Level Skips")


@lru_cache(maxsize=None)
def _wsp_col(name: str) -> int | None:
    header = sheet("DVT_Workshop")[0]
    for c in range(8, 26):
        if c < len(header) and header[c] == name:
            return c
    return None


def wsp_cost_raw(name: str, level: int) -> float | None:
    """INDEX(DVT_Workshop!$I$3:$Z$602, level, col): cost of buying `level`."""
    c = _wsp_col(name)
    if c is None or level < 1 or level > 600:
        return None
    rows = sheet("DVT_Workshop")
    r = 1 + int(level)
    if r >= len(rows) or c >= len(rows[r]):
        return None
    v = rows[r][c]
    return float(v) if isinstance(v, (int, float)) else None


def wsp_group(name: str) -> str | None:
    if name in WSP_ATTACK:
        return "Attack"
    if name in WSP_DEFENSE:
        return "Defense"
    if name in WSP_UTILITY:
        return "Utility"
    return None


@lru_cache(maxsize=4096)
def wsp_cumulative(name: str, level: int, vault_enh: int) -> float:
    """WSPCOST_SINGLE_ADJUSTED_CUMULATIVE(name, level): rows I2..I(level+1) * vault discount."""
    c = _wsp_col(name)
    if c is None or level < 1:
        return 0.0
    rows = sheet("DVT_Workshop")
    s = 0.0
    for r in range(1, min(1 + int(level), 602, len(rows))):
        v = rows[r][c] if c < len(rows[r]) else None
        s += v if isinstance(v, (int, float)) else 0.0
    return s * (1 - vault_enh * 0.025)


# ------------------------------------------------------------------ modules

@lru_cache(maxsize=None)
def module_cost_column() -> tuple[float, ...]:
    """DVT_Modules!N4:N (index 0 == N4)."""
    rows = sheet("DVT_Modules")
    return tuple(num(r[13]) if len(r) > 13 else 0.0 for r in rows[3:])


def module_level_cost(level: int) -> float | None:
    """INDEX(DVT_Modules!$N$4:$N, level)."""
    col = module_cost_column()
    if level < 1 or level > len(col):
        return None
    v = col[level - 1]
    return v if v > 0 else None


def module_invested_sum(level: int) -> float:
    """SUM(INDEX(N4:N,1):INDEX(N4:N,level)) as in EPC_MOD_DISCOUNT.

    Quirk kept from the sheet: INDEX(range, 0) is the whole column, so a
    module at level 0 contributes the sum of the entire cost column."""
    col = module_cost_column()
    if level <= 0:
        return sum(col)
    return sum(col[: int(level)])


_MOD_TYPE_COL = {"cannon": 1, "armor": 2, "generator": 3, "core": 4}


@lru_cache(maxsize=4096)
def modstat(kind: str, rarity: str | None, level: int) -> float:
    """MODSTAT_<KIND>(rarity, level): 1 + main stat."""
    if not rarity or not level or level <= 0:
        return 1.0
    rows = sheet("DVT_Modules")
    word = str(rarity).split(" ")[0]
    col = _MOD_TYPE_COL[kind]
    base = None
    for r in rows[2:17]:
        if r and r[0] == word:
            base = num(r[col])
            break
    if base is None:
        return 1.0
    steps = [num(rows[i][0]) for i in range(20, 30)]
    nxt = [num(rows[i][0]) for i in range(21, 31)]
    inc = [num(rows[i][col]) for i in range(20, 30)]
    tot = 0.0
    for s, n, k in zip(steps, nxt, inc):
        if level > n:
            tot += (n - s) * k
        elif level >= s:
            tot += (level - s) * k
    star = 1.0
    rs = str(rarity)
    if rs.endswith("*") and len(rs) >= 11:
        try:
            star = 1 + int(rs[10]) * 0.04
        except ValueError:
            star = 1.0
    return sheets_round((base + tot) * star + 1, 3)


_RARITY_COL = {"Common": 25, "Rare": 27, "Epic": 29, "Legendary": 31, "Mythic": 33, "Ancestral": 35}


def _norm(s: str) -> str:
    return "".join(ch for ch in str(s).lower() if ch.isalnum())


@lru_cache(maxsize=None)
def _substat_rows() -> dict[str, list]:
    rows = sheet("DVT_Modules")
    out = {}
    for r in rows[2:]:
        if len(r) > 23 and isinstance(r[23], str) and r[23]:
            out.setdefault(_norm(r[23]), r)
    return out


def substat_value(name: str, rarity: str) -> float:
    """Value of a module substat (DVT_Modules 'Substat Values' table)."""
    row = _substat_rows().get(_norm(name))
    if row is None:
        return 0.0
    word = str(rarity).split(" ")[0].rstrip("+")
    c = _RARITY_COL.get(word)
    if c is None or c >= len(row):
        return 0.0
    return num(row[c])


def max_substats(level: int) -> int:
    """IDS_MOD_SUBSTATS_HELPER: visible substat count by module level."""
    level = level or 0
    for lim, n in ((241, 8), (201, 7), (161, 6), (141, 5), (101, 4), (41, 3)):
        if level >= lim:
            return n
    return 2


# ------------------------------------------------------------------ UWs

@lru_cache(maxsize=None)
def _uw_stat_col(uw: str, stat: str) -> int | None:
    rows = sheet("DVT_UWs")
    head, stats = rows[0], rows[1]
    try:
        start = head.index(uw)
    except ValueError:
        return None
    for c in range(start, min(start + 8, len(stats))):
        if isinstance(stats[c], str) and stats[c].strip() == stat.strip():
            return c
    return None


def uw_cost(uw: str, stat: str, level: int):
    """DVT_UW_COST(uw, stat, level): stones to buy `level`; None = end of table (ISBLANK)."""
    c = _uw_stat_col(uw, stat)
    if c is None or level < 0 or level > 96:
        return None
    rows = sheet("DVT_UWs")
    r = 3 + int(level)
    if r >= len(rows) or c + 1 >= len(rows[r]):
        return None
    v = rows[r][c + 1]
    return v if v not in (None, "") else None


def uw_stat(uw: str, stat: str, level: int):
    c = _uw_stat_col(uw, stat)
    if c is None or level < 0:
        return None
    rows = sheet("DVT_UWs")
    r = 3 + int(level)
    if r >= len(rows) or c >= len(rows[r]):
        return None
    return rows[r][c]


def next_uwp_cost(n_uwp_unlocked: int, offset: int = 0) -> float | None:
    """EP_NEXT_UWP_COST: DVT_UWs!E6:E15 at (unlocked UW+ count + 1 + offset)."""
    rows = sheet("DVT_UWs")
    i = int(n_uwp_unlocked) + 1 + offset
    if i < 1 or i > 10:
        return None
    r = 4 + i
    v = rows[r][4] if r < len(rows) and len(rows[r]) > 4 else None
    return float(v) if isinstance(v, (int, float)) else None


# ------------------------------------------------------------------ bots

@lru_cache(maxsize=None)
def bot_stat(bot: str, stat: str, level: int):
    """DVT_BOT_STAT(bot, stat, level)."""
    rows = sheet("DVT_Bot")
    head, props = rows[0], rows[1]
    try:
        bs = head.index(bot, 8) - 8 + 1
    except ValueError:
        return None
    ps = None
    for k in range(0, 10):
        c = 8 + bs - 1 + k
        if c < len(props) and props[c] == stat:
            ps = k + 1
            break
    if ps is None:
        return None
    r = 3 + int(level)
    c = 8 + bs + ps - 2
    if r >= len(rows) or c >= len(rows[r]):
        return None
    return rows[r][c]


# ------------------------------------------------------------------ vault

@lru_cache(maxsize=None)
def _vault_row(name: str):
    for r in sheet("DVT_VAULT")[1:]:
        if r and r[0] == name:
            return r
    return None


def vault_max_level(name: str) -> int:
    r = _vault_row(name)
    return int(num(r[1])) if r else 0


def vault_cost(name: str, level: int) -> float | None:
    """DVT_VAULT_COST(name, level): price of `level` (capped at max level)."""
    r = _vault_row(name)
    if not r:
        return None
    lvl = min(int(level), vault_max_level(name))
    if lvl < 1 or 1 + lvl >= len(r):
        return None
    v = r[1 + lvl]
    return float(v) if isinstance(v, (int, float)) else None


# ------------------------------------------------------------------ cards / wave skip

@lru_cache(maxsize=None)
def _ep_helper() -> dict[int, list]:
    rows = sheet("EP_HELPER")
    return {int(r[0]): r for r in rows[1:15] if isinstance(r[0], (int, float))}


def card_ws(skip: int, has_ws: bool, card_lvl: int, has_mastery: bool, mastery_lvl: int) -> float:
    """EPC_CARD_WS: probability of `skip` wave skips."""
    offset = (9 + int(mastery_lvl) if has_mastery else 1 + int(card_lvl)) if has_ws else 1
    row = _ep_helper().get(int(skip))
    if row is None or offset >= len(row):
        return 0.0
    return num(row[offset])


@lru_cache(maxsize=None)
def ws_fup(has_ws: bool, card_lvl: int, has_m: bool, m_lvl: int) -> float:
    """EPC_WS_FUP(13, ...) = sum_{k=0..12} (k+1) * P(k)."""
    return sum((k + 1) * card_ws(k, has_ws, card_lvl, has_m, m_lvl) for k in range(13))


@lru_cache(maxsize=None)
def ws_expected(has_ws: bool, card_lvl: int, has_m: bool, m_lvl: int) -> float:
    """sum_{s=1..13} s * P(s) (the SUMPRODUCT of EPC_WSM without the has_card gate)."""
    return sum(s * card_ws(s, has_ws, card_lvl, has_m, m_lvl) for s in range(1, 14))


def wsm(has_card: bool, card_lvl: int, has_m: bool, m_lvl: int, wam: float, isd: float) -> float:
    """EPC_WSM(13, ...)."""
    if not has_card:
        return 0.0
    return ws_expected(True, card_lvl, has_m, m_lvl) * (wam - isd)
