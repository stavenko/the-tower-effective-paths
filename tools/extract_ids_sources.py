"""Extract game data tables from the IDS community spreadsheets (xlsx exports)
into clean JSON under data/sources/<source>/<table>.json.

Usage:
    python tools/extract_ids_sources.py <dir_with_xlsx> [out_dir]

<dir_with_xlsx> must contain the Google Sheets exports, named (case-insensitive,
any of the listed stems):
    IDS_Master.xlsx, Laboratory.xlsx, Workshop.xlsx, UWs.xlsx,
    Themes_Songs_Relics.xlsx, Bots.xlsx, Vault.xlsx, Cards.xlsx,
    Modules.xlsx, Guardians.xlsx, Player_Stuff.xlsx
Missing workbooks are skipped. out_dir defaults to data/sources.

The workbooks are only read as data (openpyxl, cached values; formulas are
read as text only to recover constants hard-coded in IFS(...) formulas).
Durations are converted to seconds, numbers are JSON numbers, spreadsheet
errors ("#VALUE!", "#REF!") become null. Every file has the shape
    {"name", "source": {"workbook", "sheet", "range"}, "units", ...data}
and is described in data/sources/CATALOG.md.

Also writes data/sources/<source>/named_functions.md: all defined names of
the workbook (LAMBDA named functions and named ranges).
"""
import datetime as dt
import html
import json
import re
import sys
import warnings
import zipfile
from pathlib import Path

import openpyxl
from openpyxl.utils import get_column_letter
from openpyxl.utils.datetime import to_excel

warnings.filterwarnings("ignore")

WORKBOOKS = {
    "ids_master": ["IDS_Master", "IDS Master"],
    "laboratory": ["Laboratory"],
    "workshop": ["Workshop"],
    "uws": ["UWs", "Ultimate_Weapons"],
    "themes_songs_relics": ["Themes_Songs_Relics"],
    "bots": ["Bots"],
    "vault": ["Vault"],
    "cards": ["Cards"],
    "modules": ["Modules"],
    "guardians": ["Guardians"],
    "player_stuff": ["Player_Stuff"],
}

ERRORS = {"#VALUE!", "#REF!", "#N/A", "#DIV/0!", "#NAME?", "#NUM!", "#NULL!", "#ERROR!"}


# --------------------------------------------------------------------------
# helpers
# --------------------------------------------------------------------------
def num(v):
    """Normalise a cell value: durations -> seconds, x.0 -> int, errors -> None."""
    if isinstance(v, bool):
        return v
    if isinstance(v, dt.timedelta):
        v = v.total_seconds()
    elif isinstance(v, dt.datetime):
        if v.year >= 1950:  # a real calendar date
            return v.date().isoformat()
        v = to_excel(v) * 86400  # duration stored as serial days
    elif isinstance(v, dt.date):
        return v.isoformat()
    elif isinstance(v, dt.time):
        v = v.hour * 3600 + v.minute * 60 + v.second + v.microsecond / 1e6
    if isinstance(v, float):
        r = round(v)
        if abs(v - r) < 1e-6 * max(1.0, abs(v)) and abs(v) < 1e15:
            return int(r)
        return v
    if isinstance(v, str):
        s = v.strip()
        if s in ERRORS or s.startswith("#REF"):
            return None
        return s.replace("\u200e", "").strip()
    return v


def dur(v):
    """Duration in seconds (rounded to ms) from a timedelta/datetime/number of days."""
    if isinstance(v, (dt.timedelta, dt.datetime, dt.time)):
        s = num(v)
    elif isinstance(v, (int, float)) and not isinstance(v, bool):
        s = v * 86400
    else:
        return None
    if isinstance(s, str):
        return None
    s = round(float(s), 3)
    return int(s) if s == int(s) else s


class Sheet:
    """Raw cell grid of a worksheet (1-based access, cached values)."""

    def __init__(self, ws):
        self.title = ws.title
        self.rows = [list(r) for r in ws.iter_rows(values_only=True)]

    def raw(self, r, c):
        if r < 1 or r > len(self.rows):
            return None
        row = self.rows[r - 1]
        return row[c - 1] if 0 < c <= len(row) else None

    def v(self, r, c):
        return num(self.raw(r, c))

    @property
    def nrows(self):
        return len(self.rows)

    @property
    def ncols(self):
        return max((len(r) for r in self.rows), default=0)


def trim(seq):
    seq = list(seq)
    while seq and seq[-1] is None:
        seq.pop()
    return seq


def rng(c1, r1, c2, r2):
    return f"{get_column_letter(c1)}{r1}:{get_column_letter(c2)}{r2}"


def table(sheet, header_row, first_row, cols, keys=None, stop_col=None, last_row=None):
    """Rows of a simple table. cols = list of 1-based column numbers."""
    keys = keys or [sheet.v(header_row, c) for c in cols]
    stop_col = stop_col or cols[0]
    out = []
    r = first_row
    last = last_row or sheet.nrows
    while r <= last:
        if sheet.v(r, stop_col) in (None, ""):
            if last_row is None:
                break
            r += 1
            continue
        out.append({k: sheet.v(r, c) for k, c in zip(keys, cols)})
        r += 1
    return out, r - 1


# --------------------------------------------------------------------------
# extractors
# --------------------------------------------------------------------------
def doc(name, wb, sheet, range_, units=None, **data):
    d = {"name": name, "source": {"workbook": wb, "sheet": sheet, "range": range_}}
    if units:
        d["units"] = units
    d.update(data)
    return d


def upgrade_blocks(sh, wbname):
    """DVT_UWs / DVT_Bot / DVT_Guardians layout.

    Row 1: group names ("Chain Lightning", "Chain Lightning +", "Flame Bot", ...)
    Row 2: <stat>, "Cost", <stat>, "Cost", ...
    Column left of a base group's first stat: level (0..N); rows from 4.
    Output: {group: {stat: {"value": [...], "cost": [...]}}} index = level.
    cost[i] = cost to buy level i (from i-1).
    """
    groups, level_col_of = {}, {}
    ncols = sh.ncols
    for j in range(1, ncols + 1):
        h = sh.v(2, j)
        if not isinstance(h, str) or h == "Cost" or sh.v(2, j + 1) != "Cost":
            continue
        k = j
        while k >= 1:
            g = sh.v(1, k)
            if isinstance(g, str) and not g.startswith("DVT_"):
                break
            k -= 1
        g = sh.v(1, k)
        base = g[:-1].strip() if g.endswith("+") else g
        if base not in level_col_of:
            level_col_of[base] = k - 1
        lc = level_col_of[base]
        values, costs, levels = [], [], []
        r = 1
        while r <= sh.nrows and not isinstance(sh.v(r, lc), int):
            r += 1
        first = r
        while r <= sh.nrows and isinstance(sh.v(r, lc), int):
            levels.append(sh.v(r, lc))
            values.append(sh.v(r, j))
            costs.append(sh.v(r, j + 1))
            r += 1
        values, n = trim(values), None
        n = len(values)
        groups.setdefault(g, {})[h.strip()] = {
            "first_level": levels[0] if levels else 0,
            "max_level": (levels[0] + n - 1) if levels else None,
            "value": values,
            "cost": costs[:n],
            "range": rng(j, first, j + 1, first + n - 1),
        }
    return groups


def unlock_table(sh, label):
    """'# Bots' / '# Slots' columns: count -> cost."""
    for r in range(1, 6):
        for c in range(1, 6):
            if sh.v(r, c) == label:
                rows, last = table(sh, r, r + 1, [c, c + 1], ["count", "cost"])
                return rows, rng(c, r, c + 1, last)
    return [], None


def extract_laboratory(wb, out, W):
    sh = Sheet(wb["DVT_Laboratory"])
    labs = {}
    for c in range(2, sh.ncols + 1):
        name = sh.v(1, c)
        if isinstance(name, str) and sh.v(2, c) == "Duration":
            durs, costs = [], []
            for r in range(3, sh.nrows + 1):
                lvl = sh.v(r, 1)
                if not isinstance(lvl, int) or lvl != r - 2:
                    break
                durs.append(dur(sh.raw(r, c)))
                costs.append(sh.v(r, c + 1))
            durs, costs = trim(durs), trim(costs)
            labs[name] = {"duration_s": durs, "cost": costs}
    out["laboratory/lab_levels"] = doc(
        "Длительность и стоимость исследований по уровням", W, "DVT_Laboratory", "A1:" + get_column_letter(sh.ncols) + str(sh.nrows),
        units={"duration_s": "seconds (base, без Labs Speed/релик)", "cost": "coins (base, без Labs Coin Discount)"},
        index="list index i -> level i+1 (стоимость/время покупки уровня i+1)",
        labs=labs)

    meta = {n: {} for n in labs}
    sh = Sheet(wb["DVT_Laboratory_Unlock"])
    for r in range(2, sh.nrows + 1):
        n = sh.v(r, 1)
        if not n:
            continue
        t = sh.v(r, 2)
        meta.setdefault(n, {})
        meta[n]["unlock_tier"] = int(t) if isinstance(t, str) and t.isdigit() else t
        meta[n]["unlock_wave"] = sh.v(r, 3)
    ms = Sheet(wb["Master Sheet"])
    for g in range(2, ms.ncols + 1, 5):
        if ms.v(1, g) != "Labs":
            continue
        cat = None
        for r in range(2, ms.nrows + 1):
            lab_cat = ms.v(r, g - 1)
            if isinstance(lab_cat, str) and lab_cat.isupper():
                cat = lab_cat
        for r in range(2, ms.nrows + 1):
            n = ms.v(r, g)
            if isinstance(n, str) and n:
                meta.setdefault(n, {})
                meta[n]["category"] = cat
                meta[n]["max_level"] = ms.v(r, g + 3)
    tl = Sheet(wb["Tier List"])
    for r in range(6, tl.nrows + 1):
        n = tl.v(r, 3)
        if isinstance(n, str) and n in meta:
            meta[n]["tier_list_tier"] = tl.v(r, 2)
            meta[n]["tier_list_rank"] = tl.v(r, 4)
            meta[n]["tier_list_notes"] = tl.v(r, 6)
    out["laboratory/labs"] = doc(
        "Справочник исследований: категория, макс. уровень, открытие, тир-лист", W,
        "DVT_Laboratory_Unlock + Master Sheet + Tier List", "DVT_Laboratory_Unlock!A1:C; Master Sheet!A1:BC44; Tier List!B6:F",
        units={"unlock_wave": "wave", "unlock_tier": "tier"}, labs=meta)

    cc = Sheet(wb["Cell Costs"])
    rows, last = table(cc, 3, 4, [11, 12, 13], ["multiplier", "cells_per_hour", "cells_per_day"])
    out["laboratory/lab_boost_costs"] = doc(
        "Стоимость ускорения лаборатории ячейками (cells)", W, "Cell Costs", rng(11, 3, 13, last),
        units={"cells_per_hour": "cells/hour per lab", "cells_per_day": "cells/day per lab"}, rows=rows)


def extract_workshop(wb, out, W):
    sh = Sheet(wb["DVT_Workshop"])
    vals, plus = {}, {}
    for c in range(2, 8):
        n = sh.v(1, c)
        col = [sh.v(r, c) for r in range(2, sh.nrows + 1)]
        vals[n] = trim(col)
    for c in range(9, 27):
        n = sh.v(1, c)
        col = [sh.v(r, c) for r in range(2, sh.nrows + 1)]
        plus[n] = trim(col)
    out["workshop/ws_values"] = doc(
        "Значения улучшений мастерской по уровням (только 6 статов, которые табулированы)", W, "DVT_Workshop",
        "A1:G" + str(sh.nrows), index="list index = level (0 = базовое значение)",
        units={"Damage": "flat", "Health": "flat", "Health Regen": "flat/s", "Defense Absolute": "flat",
               "Damage / Meter": "fraction", "Lifesteal": "fraction (%)"}, values=vals)
    out["workshop/ws_plus_costs"] = doc(
        "Стоимость Workshop Enhancements (WS+) по уровням", W, "DVT_Workshop", "H1:Z" + str(sh.nrows),
        index="list index = level; cost[i] = цена покупки уровня i", units={"cost": "coins"}, costs=plus)
    ms = Sheet(wb["Master Sheet"])
    ws_rows, ws_plus = [], []
    for r in range(3, ms.nrows + 1):
        n = ms.v(r, 3)
        if isinstance(n, str) and n:
            ws_rows.append({"name": n, "max_level": ms.v(r, 14)})
        n2 = ms.v(r, 16)
        if isinstance(n2, str) and n2 and not n2.startswith("↓"):
            ws_plus.append({"label": n2, "max_level": ms.v(r, 23)})
    out["workshop/ws_max_levels"] = doc(
        "Список улучшений мастерской и WS+ с максимальными уровнями", W, "Master Sheet", "C3:W" + str(ms.nrows),
        workshop=ws_rows, enhancements=ws_plus)


def extract_uws(wb, out, W):
    sh = Sheet(wb["DVT_UWs"])
    out["uws/uw_upgrades"] = doc(
        "Ультимативное оружие (UW) и UW+: значение и стоимость по уровням", W, "DVT_UWs", "A1:" + get_column_letter(sh.ncols) + str(sh.nrows),
        units={"cost": "stones (⧌)", "value": "единицы стата (x множитель, s секунды, доли для %)"},
        index="value[i]/cost[i] — уровень first_level+i; cost = цена покупки этого уровня",
        groups=upgrade_blocks(sh, W))
    au = Sheet(wb["All UWs"])
    uw, uwp = [], []
    for r in range(5, au.nrows + 1):
        a, b, c, d = au.v(r, 2), au.v(r, 3), au.v(r, 4), au.v(r, 5)
        if isinstance(a, int):
            uw.append({"count": a, "cost": b})
        if isinstance(c, int):
            uwp.append({"count": c, "cost": d})
    out["uws/uw_unlock_costs"] = doc(
        "Стоимость открытия N-го UW и N-го UW+", W, "All UWs", "B4:E" + str(au.nrows),
        units={"cost": "stones"}, uw=uw, uw_plus=uwp)


def extract_bots(wb, out, W):
    sh = Sheet(wb["DVT_Bot"])
    unlock, ur = unlock_table(sh, "# Bots")
    out["bots/bot_upgrades"] = doc(
        "Боты: значение и стоимость улучшений по уровням", W, "DVT_Bot", "A1:" + get_column_letter(sh.ncols) + str(sh.nrows),
        units={"cost": "medals (⧓)"}, groups=upgrade_blocks(sh, W))
    out["bots/bot_unlock_costs"] = doc(
        "Стоимость открытия N-го бота", W, "DVT_Bot", ur, units={"cost": "medals"}, rows=unlock)


def extract_guardians(wb, out, W):
    sh = Sheet(wb["DVT_Guardians"])
    unlock, ur = unlock_table(sh, "# Slots")
    out["guardians/guardian_upgrades"] = doc(
        "Гардиан-чипы: значение и стоимость улучшений по уровням", W, "DVT_Guardians", "A1:" + get_column_letter(sh.ncols) + str(sh.nrows),
        units={"cost": "bits (⧈)"}, groups=upgrade_blocks(sh, W))
    out["guardians/guardian_slot_costs"] = doc(
        "Стоимость открытия N-го слота чипа", W, "DVT_Guardians", ur, units={"cost": "bits"}, rows=unlock)


def extract_vault(wb, out, W):
    sh = Sheet(wb["DVT_VAULT"])
    rows = []
    for r in range(2, sh.nrows + 1):
        n = sh.v(r, 1)
        if not n:
            continue
        inc = sh.v(r, 3)
        rows.append({"upgrade": n, "max_level": sh.v(r, 2),
                     "per_level": None if isinstance(inc, bool) else inc,
                     "is_unlock": isinstance(inc, bool),
                     "is_section_unlock": str(n).endswith(" Section"),
                     "costs": trim(sh.v(r, c) for c in range(4, sh.ncols + 1))})
    ms = Sheet(wb["Master Sheet"])
    where = {}
    for g in (2, 10, 18):
        tree, section = None, None
        for r in range(1, ms.nrows + 1):
            t = ms.v(r, g - 1)
            if isinstance(t, str) and t.startswith("↓"):
                tree = t.strip("↓ ").strip()
            s = ms.v(r, g)
            if isinstance(s, str) and s.endswith("Section"):
                section = s
            n = ms.v(r, g + 1)
            if isinstance(n, str) and n and r > 1:
                where.setdefault(n, {"tree": tree, "section": section})
    for x in rows:
        x.update(where.get(x["upgrade"], {}))
    out["vault/vault_upgrades"] = doc(
        "Vault: улучшения, макс. уровень, прирост за уровень, цены уровней", W, "DVT_VAULT + Master Sheet",
        "DVT_VAULT!A1:AG" + str(sh.nrows),
        units={"costs": "keys (🔑); costs[i] = цена уровня i+1", "per_level": "прирост стата за уровень (доля для %)"},
        note="DVT_VAULT_STAT = base + level*per_level, base=1 для 'Ad Gem Stack', иначе 0",
        upgrades=rows)


def extract_modules(wb, out, W):
    sh = Sheet(wb["DVT_Modules"])
    base, last = table(sh, 2, 3, [2, 3, 4, 5, 6], ["rarity", "Cannon", "Armor", "Generator", "Core"])
    assist, last2 = table(sh, 1, 2, [8, 9, 10, 11], ["assist_level", "me_cost", "se_cost", "percent"])
    rcost, last3 = table(sh, 1, 2, [15, 16], ["rarity", "cost"])
    uniques = {}
    for c, t in zip((19, 20, 21, 22), ("Cannon", "Armor", "Generator", "Core")):
        uniques[t] = [x for x in trim(sh.v(r, c) for r in range(4, sh.nrows + 1)) if x]
    subnames = {}
    for c, t in zip((26, 27, 28, 29), ("Cannon", "Armor", "Generator", "Core")):
        subnames[t] = [x for x in trim(sh.v(r, c) for r in range(4, sh.nrows + 1)) if x]
    rar = ["Common", "Rare", "Epic", "Legendary", "Mythic", "Ancestral"]
    subs = []
    for r in range(3, sh.nrows + 1):
        n = sh.v(r, 31)
        if not n:
            continue
        subs.append({"substat": n, **{k: sh.v(r, 33 + 2 * i) for i, k in enumerate(rar)}})
    out["modules/module_base_stats"] = doc(
        "Основной стат модулей по редкости (Cannon=Damage, Armor=HP, Generator=Coin, Core=UW)", W, "DVT_Modules",
        rng(2, 2, 6, last), units={"value": "множитель на уровень модуля (см. named_functions)"}, rows=base)
    out["modules/module_assist_levels"] = doc(
        "Уровни Module Assist / Shard-эффекты (ME/SE): стоимость и процент", W, "DVT_Modules", rng(8, 1, 11, last2),
        units={"me_cost": "stones", "se_cost": "stones", "percent": "fraction"}, rows=assist)
    out["modules/module_rarity_cost"] = doc(
        "Стоимость (shards) редкости модуля", W, "DVT_Modules", rng(15, 1, 16, last3), rows=rcost)
    out["modules/module_names"] = doc(
        "Уникальные модули и имена сабстатов по типу", W, "DVT_Modules", "S2:AC", uniques=uniques, substats=subnames)
    out["modules/module_substats"] = doc(
        "Значения сабстатов модулей по редкости", W, "DVT_Modules", "AE3:AR" + str(sh.nrows),
        units={"value": "как в игре: доли для %, x для множителей, m метры, s секунды"}, rows=subs)
    mc = Sheet(wb["Module Costs"])
    rows, last = table(mc, 2, 3, [2, 3, 6], ["level", "shards", "coins"])
    out["modules/module_level_costs"] = doc(
        "Стоимость прокачки модуля по уровням", W, "Module Costs", rng(2, 2, 8, last),
        units={"shards": "shards за уровень", "coins": "coins за уровень"}, rows=rows)
    ov = Sheet(wb["Overview"])
    effects = []
    for left, eff, r0 in ((2, 4, 5), (10, 12, 13)):
        mtype = None
        for r in range(1, ov.nrows + 1):
            n = ov.v(r, left)
            if isinstance(n, str) and n.endswith("Modules"):
                mtype = n.replace(" Modules", "")
                continue
            e = ov.v(r, eff)
            if isinstance(n, str) and isinstance(e, str) and e != "Effect":
                effects.append({"type": mtype, "module": n.split("\n")[0].strip(), "effect": e,
                                **{k: ov.v(r, r0 + i) for i, k in enumerate(["Epic", "Legendary", "Mythic", "Ancestral"])}})
    out["modules/unique_effects"] = doc(
        "Уникальные эффекты модулей по редкости ([x] в описании)", W, "Overview", "B4:P" + str(ov.nrows), rows=effects)


IFS_PAIR = re.compile(r'K\d+\s*=\s*(\d+)\s*,\s*"([^"]*)"')


def simple_level_formula(f):
    """Evaluate tiny arithmetic formulas like '"+"&K24*2' or '2% + K35*3%' for levels 1..7."""
    ms = re.findall(r"[0-9.%\s+*]*K\d+[0-9.%\s+*]*", f)
    if not ms:
        return None
    expr = re.sub(r"(\d+(?:\.\d+)?)%", r"(\1/100)", ms[-1])
    out = {}
    for lvl in range(1, 8):
        e = re.sub(r"K\d+", str(lvl), expr)
        if not re.fullmatch(r"[0-9.+*/() ]+", e):
            return None
        out[lvl] = round(eval(e, {"__builtins__": {}}), 10)  # digits/operators only (checked above)
    return out


def extract_cards(wb, wbf, out, W):
    sh = Sheet(wb["Card and Mastery Tracker"])
    shf = wbf["Card and Mastery Tracker"]
    cards = []
    for r in range(4, sh.nrows + 1):
        name = sh.v(r, 8)
        if not isinstance(name, str) or not name:
            continue
        f = shf.cell(r, 9).value
        lv = {}
        if isinstance(f, str):
            for k, v in IFS_PAIR.findall(f):
                s = v.strip().lstrip("x")
                try:
                    lv[int(k)] = float(s.rstrip("%")) / (100 if s.endswith("%") else 1)
                except ValueError:
                    lv[int(k)] = v
            if not lv:
                lv = simple_level_formula(f)
        else:
            lv = None
        cards.append({"card": name, "values_by_level": lv, "value_formula": f,
                      "mastery": sh.v(r, 18), "mastery_per_level": sh.v(r, 20), "mastery_stone_cost": sh.v(r, 22)})
    fm = shf.cell(4, 13).value
    copies = {int(k): int(v) for k, v in IFS_PAIR.findall(fm or "") if v.isdigit()}
    misc = {"cards_required_for_completion": sh.v(4, 5), "gems_required_for_completion": sh.v(5, 5),
            "stones_required_for_completion": sh.v(6, 5),
            "drop_chance": {sh.v(9, c): sh.v(10, c) for c in (3, 4, 5)},
            "max_slots": sh.v(13, 5), "vault_slots": sh.v(14, 5)}
    out["cards/cards"] = doc(
        "Карты: значение по уровню (1..7) и мастерство", W, "Card and Mastery Tracker", "H4:Y" + str(sh.nrows),
        units={"values_by_level": "множитель/значение карты на уровне (из формулы IFS в колонке I)",
               "mastery_per_level": "прирост эффекта мастерства за уровень лаборатории '<Card> Mastery' (эффект = 1+(lvl+1)*x)",
               "mastery_stone_cost": "stones за покупку мастерства"},
        copies_required_for_level=copies,
        copies_note="копий карты нужно, чтобы перейти на уровень (ключ = текущий уровень; Locked→1). Всего 80 копий до 7 уровня (N-колонка), 20 гемов за копию.",
        cards=cards, misc=misc)


def extract_themes(wb, out, W):
    sh = Sheet(wb["Themes & Songs"])
    events, specials, guild = [], [], []
    sect = "events"
    for r in range(3, sh.nrows + 1):
        b = sh.v(r, 2)
        if b == "SPECIALS":
            sect = "specials"; continue
        if b == "GUILD REWARDS":
            sect = "guild"; continue
        if b == "Tower Skin":
            continue
        tower, bg, ev = sh.v(r, 3), sh.v(r, 6), sh.v(r, 8)
        if not (tower or bg or ev):
            continue
        item = {"tower_skin": tower, "background": bg, "event": ev}
        if sect == "events":
            item["reroll"] = sh.v(r, 9); events.append(item)
        elif sect == "specials":
            specials.append(item)
        else:
            item.update({"guardian_skins": [x for x in (sh.v(r, 13), sh.v(r, 15)) if isinstance(x, str) and x != "/"],
                         "banner": sh.v(r, 19)})
            guild.append(item)
    tiers, songs = [], []
    for r in range(3, 27):
        if sh.v(r, 13):
            tiers.append({"skin": sh.v(r, 13), "tier": sh.v(r, 14), "source": sh.v(r, 15)})
    for r in range(29, 33):
        if isinstance(sh.v(r, 13), str):
            songs.append(sh.v(r, 13))
    out["themes_songs_relics/themes_songs"] = doc(
        "Темы (скины башни/фоны), скины милстоунов, песни, награды гильдии; бонус за каждый предмет", W, "Themes & Songs",
        "B2:X66", bonus_per_item={"tower_skin": 0.004, "background": 0.008, "tier_skin": 0.004, "song": 0.006,
                                  "guardian_skin": 0.006, "banner": 0.006},
        bonus_note="бонус суммируется по владению (COUNTIF*%); цель бонуса в таблице не подписана (IDS_THEMES_BOOST)",
        events=events, specials=specials, guild_rewards=guild, tier_skins=tiers, songs=songs)
    rl = Sheet(wb["Relics"])
    keys = ["id_order", "rarity", "n", "relic", "bonus_type", "value", None, "event", "unlocked_by", "type", "last_seen"]
    rows = []
    for r in range(3, rl.nrows + 1):
        if not rl.v(r, 5):
            continue
        rows.append({k: rl.v(r, 2 + i) for i, k in enumerate(keys) if k})
    out["themes_songs_relics/relics"] = doc(
        "Реликвии: редкость, тип бонуса, значение, как получить", W, "Relics", "B2:L" + str(rl.nrows),
        units={"value": "доля (0.03 = +3%)"}, rows=rows)


def extract_player(wb, out, W):
    sh = Sheet(wb["DVT_PlayerAndStuff"])
    tiers, _ = table(sh, 2, 3, [2, 3], ["tier", "tier_plus"])
    dm, l1 = table(sh, 2, 3, [5, 6, 7, 8], ["tier", "coins", "shards", "gems"])
    box, l2 = table(sh, 2, 3, [9, 10, 11, 12, 13, 14, 15], ["box", "missions_required", "coins_mult", "gems", "medals", "stones", "tokens"])
    guild, l3 = table(sh, 2, 3, [17, 18, 19, 20, 21, 22], ["box", "tokens_required", "tokens", "bits", "coins_mult", "gems"])
    out["player_stuff/rewards"] = doc(
        "Награды: ежедневные миссии, ящики миссий, вклад в гильдию; список тиров", W, "DVT_PlayerAndStuff", "A1:V" + str(sh.nrows),
        note="coins в ящиках умножаются на DVT_PS_DAILYM_COINS(tier) (см. named_functions)",
        tiers=tiers, daily_missions=dm, daily_mission_boxes=box, guild_contribution=guild)
    bc = Sheet(wb["DVT_BattleConditions"])
    waves = [bc.v(1, c) for c in range(4, 23)]
    rows = []
    for r in range(2, bc.nrows + 1):
        if not bc.v(r, 2) or not bc.v(r, 3):
            continue
        rows.append({"league": bc.v(r, 2), "condition": bc.v(r, 3),
                     "levels": [bc.v(r, c) for c in range(4, 23)]})
    leagues, _ = table(bc, 1, 2, list(range(24, 33)),
                       ["league", "more_bosses", "skip_decay", "skip_reduction", "more_fleets", "more_elites", "always_on", "random_bcs", "notes"])
    out["player_stuff/battle_conditions"] = doc(
        "Battle Conditions турниров: сила условия в зависимости от волны", W, "DVT_BattleConditions", "A1:AF" + str(bc.nrows),
        units={"levels": "сила условия (%), по порогам волн wave_thresholds"},
        wave_thresholds=waves, rows=rows, leagues=leagues)
    pp = Sheet(wb["Perk PWR"])
    base, _ = table(pp, 2, 3, [7, 8], ["perk_number", "base_wave"])
    perks, _ = table(pp, 3, 4, [15, 16], ["perk", "max_count"])
    out["player_stuff/perks"] = doc(
        "Перки: максимальное число выборов и базовые требования волн (Perk Wave Requirement)", W, "Perk PWR",
        "G2:L; O4:P38", units={"base_wave": "wave"}, perks=perks, perk_wave_requirement=base)
    mr = Sheet(wb["Milestone Rewards"])
    tiers_out = []
    for c in range(1, mr.ncols + 1):
        t = mr.v(1, c)
        if isinstance(t, str) and t.startswith("Tier"):
            std, prem = [], []
            for r in range(12, mr.nrows + 1):
                w = mr.v(r, 1)
                if not isinstance(w, (int, float)):
                    continue
                if mr.v(r, c):
                    std.append({"wave": w, "type": mr.v(r, c), "amount": mr.v(r, c + 1)})
                if mr.v(r, c + 2):
                    prem.append({"wave": w, "type": mr.v(r, c + 2), "amount": mr.v(r, c + 3)})
            tiers_out.append({"tier": t, "standard": std, "premium": prem})
    out["player_stuff/milestone_rewards"] = doc(
        "Награды милстоунов по тирам и волнам (standard / premium pass)", W, "Milestone Rewards", "A1:DA34",
        units={"amount": "количество; для lab/unlock/card/skin/relic — название"}, tiers=tiers_out)
    es = Sheet(wb["Elite Spawn"])
    out["player_stuff/elite_spawn"] = doc(
        "Шанс появления элиток по тирам и волнам (сырая сетка)", W, "Elite Spawn", "B2:AB23",
        grid=[trim(es.v(r, c) for c in range(2, es.ncols + 1)) for r in range(2, es.nrows + 1)])
    ei = Sheet(wb["Enemies Immunities"])
    out["player_stuff/enemy_immunities"] = doc(
        "Иммунитеты врагов к эффектам (сырая сетка)", W, "Enemies Immunities", "B2:K31",
        grid=[trim(ei.v(r, c) for c in range(2, ei.ncols + 1)) for r in range(2, ei.nrows + 1)])


def extract_ids_master(wb, out, W):
    sh = Sheet(wb["DVT_IDS"])
    rows, last = table(sh, 2, 3, [1, 2, 3, 4], ["spreadsheet", "sheet", "name", "range"])
    ids, _ = table(sh, 2, 3, [10, 11], ["spreadsheet_name", "id"])
    out["ids_master/named_ranges_registry"] = doc(
        "Реестр именованных диапазонов всех IDS-таблиц и ID таблиц", W, "DVT_IDS", rng(1, 2, 11, last),
        ranges=rows, spreadsheet_ids=ids)
    ids_ = Sheet(wb["_IDS"])
    sections = []
    for c in range(1, ids_.ncols + 1):
        s = ids_.v(1, c)
        if isinstance(s, str):
            sections.append({"section": s, "column": get_column_letter(c),
                             "header_row2": trim(ids_.v(2, cc) for cc in range(c, min(c + 6, ids_.ncols + 1)))})
    labels = {}
    for c in range(1, ids_.ncols + 1):
        col = [ids_.v(r, c) for r in range(2, ids_.nrows + 1)]
        strs = [x for x in col if isinstance(x, str)]
        if len(strs) >= 5 and len(strs) >= 0.6 * len([x for x in col if x is not None]):
            labels[get_column_letter(c)] = trim(col)
    out["ids_master/ids_state_layout"] = doc(
        "Структура листа _IDS (куда сводятся данные игрока из всех таблиц): секции и колонки-ключи", W, "_IDS",
        "A1:" + get_column_letter(ids_.ncols) + str(ids_.nrows), sections=sections, key_columns=labels)


# --------------------------------------------------------------------------
def named_functions_md(path, title):
    with zipfile.ZipFile(path) as z:
        x = z.read("xl/workbook.xml").decode("utf-8")
    m = re.search(r"<definedNames>(.*?)</definedNames>", x, re.S)
    items = []
    if m:
        for attrs, body in re.findall(r"<definedName ([^>]*)>(.*?)</definedName>", m.group(1), re.S):
            name = re.search(r'name="([^"]+)"', attrs).group(1)
            if name.startswith("Z_") or name.startswith("_xlnm"):
                continue
            items.append((name, html.unescape(body)))
    seen, uniq = set(), []
    for n, b in items:
        if (n, b) not in seen:
            seen.add((n, b))
            uniq.append((n, b))
    lam = sorted([i for i in uniq if i[1].lstrip().startswith("LAMBDA")])
    rngs = sorted([i for i in uniq if not i[1].lstrip().startswith("LAMBDA")])
    lines = [f"# Named functions / ranges — {title}", "",
             f"Источник: defined names в xl/workbook.xml ({len(lam)} LAMBDA, {len(rngs)} диапазонов). "
             "Тела функций — как есть (Google Sheets).", "", "## LAMBDA functions", ""]
    for n, b in lam:
        lines += [f"### {n}", "", "```", b.strip(), "```", ""]
    lines += ["## Named ranges", "", "| name | range |", "|---|---|"]
    for n, b in rngs:
        lines.append(f"| `{n}` | `{b.strip()}` |")
    return "\n".join(lines) + "\n"


def find(dirp, stems):
    files = {p.stem.lower().replace(" ", "_"): p for p in Path(dirp).glob("*.xlsx")}
    for s in stems:
        p = files.get(s.lower().replace(" ", "_"))
        if p:
            return p
    return None


def main():
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(1)
    src = Path(sys.argv[1])
    outdir = Path(sys.argv[2]) if len(sys.argv) > 2 else Path(__file__).resolve().parent.parent / "data" / "sources"
    out = {}
    done = []
    for key, stems in WORKBOOKS.items():
        p = find(src, stems)
        if not p:
            print(f"skip {key}: no xlsx")
            continue
        wb = openpyxl.load_workbook(p, data_only=True, read_only=True)
        title = p.stem
        try:
            ver = None
            if "EXPORT" in wb.sheetnames:
                ver = Sheet(wb["EXPORT"]).v(1, 1)
            title = f"{p.stem} ({ver})" if ver else p.stem
        except Exception:
            pass
        fn = {
            "laboratory": extract_laboratory, "workshop": extract_workshop, "uws": extract_uws,
            "bots": extract_bots, "guardians": extract_guardians, "vault": extract_vault,
            "modules": extract_modules, "themes_songs_relics": extract_themes,
            "player_stuff": extract_player, "ids_master": extract_ids_master,
        }.get(key)
        if key == "cards":
            wbf = openpyxl.load_workbook(p, data_only=False)
            extract_cards(wb, wbf, out, title)
        elif fn:
            fn(wb, out, title)
        d = outdir / key
        d.mkdir(parents=True, exist_ok=True)
        (d / "named_functions.md").write_text(named_functions_md(p, title), encoding="utf-8")
        done.append(title)
    for k, v in out.items():
        f = outdir / f"{k}.json"
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_text(json.dumps(v, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
        print(f"wrote {f.relative_to(outdir.parent.parent) if outdir.is_absolute() else f} ({f.stat().st_size // 1024} KB)")
    print("workbooks:", ", ".join(done))


if __name__ == "__main__":
    main()
