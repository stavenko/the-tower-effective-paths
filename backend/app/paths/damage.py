"""Damage tab: port of the sheets 'eDamage' (time & coins), 'eDamage Stone'
and 'eDamage Keys' of Effective Paths v5.13.03.

The objective (eDamage!FJ) lives in damage_calc.edamage(); this module
declares the candidates of each path with the sheet's costs and exclusion
rules. Column references in comments point at the original sheets.
"""
from __future__ import annotations

import math

from ..engine import Candidate, Cost, PathModel
from . import damage_calc as dc
from .damage_calc import ctx_for
from .damage_calc import edamage_memo as edamage

# ---------------------------------------------------------------------------
# shared helpers


def _lab_limit(c):
    return dc.limit_value(c.ex["dmg_lab_limit"])


def _level_check(level_next, target, mx):
    """EPG_LEVEL_CHECK: True when the next level is above target (or max)."""
    lim = target if target not in (None, "") else mx
    return level_next > lim


def time_metric(p, cost: Cost) -> float:
    """EPG_LAB_COST for labs (seconds > 0) and farm time for coin-only items.

    Lab: duration = adjusted duration / lab speed-up (days),
    coin_days = adjusted cost / (Coin/Hour * 23); if coin_days <= 0 -> duration,
    else by mode FTO / DO / MAX(D,FT) / sum. Coin-only (WS+, modules): farm
    time; such items are not offered in DO mode (the sheet leaves them blank).
    """
    s = p.settings
    cpd = s.coin_per_hour * 23.0
    mode = str(s.cost_mode).upper()
    coin_days = cost.coins / cpd if cpd > 0 else 0.0
    if cost.seconds > 0:
        dur = cost.seconds / max(s.lab_speedup, 1e-9) / 86400.0
        if coin_days <= 0:
            return dur
        if mode == "FTO":
            return coin_days
        if mode == "DO":
            return dur
        if mode.startswith("MAX"):
            return max(dur, coin_days)
        return dur + coin_days
    if mode == "DO":
        return 0.0
    return coin_days


def _changed(levels, new):
    for k, v in new.items():
        if levels.get(k) != v:
            return k, v - levels.get(k, 0)
    return None, 0


# ---------------------------------------------------------------------------
# eDamage (time & coins): 46 candidates, columns BO:DI / GQ:IK


def _lab(cid, lab_name, purpose, hide=None, cost_lab=None, target=True, name=None):
    cost_lab = cost_lab or lab_name
    mx = dc.LAB_MAX[lab_name]

    def step(p, levels):
        c = ctx_for(p)
        lvl = levels[cid]
        if c.base[cid] + _lab_limit(c) <= lvl:
            return None
        if hide and hide(c, levels):
            return None
        tgt = c.lab_targets.get(lab_name) if target else None
        if lab_name == "Range":
            tgt = min(tgt, 80) if tgt not in (None, "") else None
        if _level_check(lvl + 1, tgt, mx):
            return None
        coins = dc.lab_cost_coins(c, cost_lab, lvl)
        secs = dc.lab_duration_s(c, cost_lab, lvl)
        if coins is None and secs is None:
            return None
        return 1, Cost(coins=coins or 0.0, seconds=secs or 0.0)

    return Candidate(cid, name or lab_name, "card_mastery" if cost_lab == "Card Mastery" else "lab",
                     purpose, step, lambda p, mx=mx: mx)


WSP_MAX = {"Damage": 600, "Critical Factor": 600, "Super Crit Mult": 600, "Attack Speed": 100,
           "Damage/Meter": 600, "Rend Armor": 600, "Cash Bonus": 600}
# eDamage!HC/HF/HH/HL/HQ: WS+ only after this much was spent on attack WS+ (GP)
WSP_SPENT = {"Critical Factor": 5e11, "Super Crit Mult": 5e13, "Attack Speed": 5e14, "Damage/Meter": 5e12,
             "Rend Armor": 5e10}


def _wsp(name, title, purpose, hide=None):
    cid = f"wsp:{name}"
    mx = WSP_MAX[name]

    def step(p, levels):
        c = ctx_for(p)
        lvl = levels[cid]
        if not c.ws_enh or c.attack_disso or (hide and hide(c, levels)):
            return None
        if lvl + 1 > mx or lvl >= 600 or c.base[cid] + dc.limit_value(c.ex["dmg_wsplus_limit"]) <= lvl:
            return None
        if name in WSP_SPENT and dc.wsp_spent(c, levels) < WSP_SPENT[name]:
            return None
        coins = dc.wsp_cost(c, name, lvl + 1)
        if not coins:
            return None
        return 1, Cost(coins=coins)

    return Candidate(cid, title, "wsplus", purpose, step, lambda p, mx=mx: mx)


def _module(slot, title, purpose, hide=None):
    cid = f"mod:{slot}"

    def step(p, levels):
        c = ctx_for(p)
        lvl = levels[cid]
        if hide and hide(c, levels):
            return None
        if lvl >= 300 or lvl <= 160 or c.base[cid] + dc.limit_value(c.ex["dmg_module_limit"]) <= lvl:
            return None
        cost = dc.module_coin_cost(lvl)
        if not cost:
            return None
        return 1, Cost(coins=cost * c.mod_coin_disc)

    return Candidate(cid, title, "module", purpose, step, lambda p: 300)


def _spotlight_missiles():
    """eDamage!HR: Spotlight Missiles is always costed up to level 18 at once."""
    cid = "lab:Spotlight Missiles"

    def step(p, levels):
        c = ctx_for(p)
        lvl = levels[cid]
        if c.base[cid] + _lab_limit(c) <= lvl:
            return None
        # FZ2 uses the static BG35 = AND(SL owned, Spotlight Missiles lab > 0 at start):
        # with the lab at 0 the candidate is never offered (sheet quirk, kept).
        if not (_bg(c, "Spotlight") and c.bg35_static):
            return None
        if _level_check(lvl + 1, c.lab_targets.get("Spotlight Missiles"), 18):
            return None
        coins = secs = 0.0
        for l in range(lvl, 18):
            coins += dc.lab_cost_coins(c, "Spotlight Missiles", l) or 0.0
            secs += dc.lab_duration_s(c, "Spotlight Missiles", l) or 0.0
        if secs <= 0:
            return None
        return 18 - lvl, Cost(coins=coins, seconds=secs)

    return Candidate(cid, "Spotlight Missiles", "lab",
                     "Ракеты прожектора: перезарядка SLM 20-ур. сек (считается сразу до 18 ур.)", step,
                     lambda p: 18)


def _bg(c, uw):
    if uw == "Poison Swamp":
        return c.uw_owned[uw] and not c.uw_disso and c.ps_beta
    return c.uw_owned[uw] and not c.uw_disso


def _mastery_has(c, card):
    act, _, own = c.card(card)
    return own and c.cards_on and act


def _lr_locked(c):
    return c.base["uw:Spotlight:Light Range"] < 0


def time_candidates():
    D = lambda c, l: c.attack_disso
    hide_nonuw = lambda c: bool(c.ex["dmg_hide_non_uw"])
    ws_dpm0 = lambda c: c.W("Damage / Meter") == 0
    pf = lambda c: c.uprim["Project Funding"] + c.uassist["Project Funding"]
    return [
        _lab("lab:Damage", "Damage", "Урон башни +2% за уровень", D),
        _wsp("Damage", "Damage +", "Усиление мастерской: урон +1% за уровень"),
        _lab("lab:Damage Mastery", "Damage Mastery", "Мастерство карты Damage: множитель карты урона",
             lambda c, l: c.attack_disso or not _mastery_has(c, "Damage"), cost_lab="Card Mastery"),
        _lab("lab:Standard Perks Bonus", "Standard Perks Bonus", "Сила стандартных перков (перк урона)",
             lambda c, l: c.attack_disso or not c.perk_dmg),
        _lab("lab:Improve Trade-off Perks", "Improve Trade-off Perks", "Перк «урон / здоровье боссов» сильнее",
             lambda c, l: c.attack_disso or not c.perk_boss),
        _lab("lab:Shock Multiplier", "Shock Multiplier", "Множитель шока от Chain Lightning",
             lambda c, l: c.attack_disso or not (_bg(c, "Chain Lightning") and c.L("Chain Lightning Shock") == 1)),
        _lab("lab:Demon Mode Mastery", "Demon Mode Mastery", "Мастерство Demon Mode: множитель урона",
             lambda c, l: c.attack_disso or not _mastery_has(c, "Demon Mode"), cost_lab="Card Mastery"),
        _lab("lab:Starting Cash", "Starting Cash", "Стартовые деньги (Project Funding в Util Disso)",
             lambda c, l: not c.util_disso, target=False),
        _wsp("Cash Bonus", "Cash Bonus +", "Больше денег для Project Funding",
             lambda c, l: pf(c) == 0 or c.util_disso),
        _lab("lab:Cash Bonus", "Cash Bonus", "Больше денег для Project Funding"),
        _lab("lab:Critical Chance Mastery", "Critical Chance Mastery", "Мастерство крит. шанса: крит и суперкрит",
             lambda c, l: c.attack_disso or not _mastery_has(c, "Critical Chance"), cost_lab="Card Mastery"),
        _lab("lab:Critical Factor", "Critical Factor", "Крит. множитель +3% за уровень", D),
        _wsp("Critical Factor", "Critical Factor +", "Усиление крит. множителя +1%"),
        _lab("lab:Super Crit Chance", "Super Crit Chance", "Шанс суперкрита +0.1%", D),
        _lab("lab:Super Crit Multi", "Super Crit Multi", "Множитель суперкрита +2%",
             lambda c, l: c.attack_disso or c.W("Super Critical Chance") == 0),
        _wsp("Super Crit Mult", "Super Crit Mult +", "Усиление множителя суперкрита +1%"),
        _lab("lab:Attack Speed", "Attack Speed", "Скорость атаки +2% (больше пуль в секунду)",
             lambda c, l: c.attack_disso or (hide_nonuw(c) and not _bg(c, "Chain Lightning") and not c.uw_disso)),
        _wsp("Attack Speed", "Attack Speed +", "Усиление скорости атаки +1%",
             lambda c, l: hide_nonuw(c) and not _bg(c, "Chain Lightning") and not c.uw_disso),
        _lab("lab:Attack Speed Mastery", "Attack Speed Mastery", "Мастерство карты скорости атаки",
             lambda c, l: c.attack_disso or not _mastery_has(c, "Attack Speed") or
             (hide_nonuw(c) and not _bg(c, "Chain Lightning")), cost_lab="Card Mastery"),
        _lab("lab:Range", "Range", "Дальность +2% (урон за метр, прожектор)",
             lambda c, l: c.attack_disso or (hide_nonuw(c) and _lr_locked(c))),
        _lab("lab:Damage / Meter", "Damage / Meter", "Урон за метр дистанции +2%",
             lambda c, l: c.attack_disso or ws_dpm0(c) or (hide_nonuw(c) and _lr_locked(c) and not c.uw_disso)),
        _wsp("Damage/Meter", "Damage/Meter +", "Усиление урона за метр +1%",
             lambda c, l: ws_dpm0(c) or (hide_nonuw(c) and _lr_locked(c) and not c.uw_disso)),
        _lab("lab:Range Mastery", "Range Mastery", "Мастерство карты дальности: урон за метр",
             lambda c, l: c.attack_disso or not _mastery_has(c, "Range") or ws_dpm0(c) or
             (hide_nonuw(c) and _lr_locked(c)), cost_lab="Card Mastery"),
        _lab("lab:Super Tower Bonus", "Super Tower Bonus", "Бонус карты Super Tower +3%",
             lambda c, l: not (c.cards_on and c.card("Super Tower")[0]) or
             (hide_nonuw(c) and not _mastery_has(c, "Super Tower"))),
        # FX2 only checks the level: offered even without the card (gain 0), as in the sheet
        _lab("lab:Super Tower Mastery", "Super Tower Mastery", "Мастерство Super Tower: перезарядка и бонус UW",
             None, cost_lab="Card Mastery"),
        _lab("lab:Max Rend Armor Multiplier", "Max Rend Armor Multiplier", "Максимальный множитель Rend Armor",
             lambda c, l: c.attack_disso or not c.rend or
             (hide_nonuw(c) and c.L("Swamp Rend") == 0 and not c.uw_disso)),
        _wsp("Rend Armor", "Rend Armor +", "Усиление Rend Armor +1%",
             lambda c, l: not c.rend or (hide_nonuw(c) and c.L("Swamp Rend") == 0 and not c.uw_disso)),
        _spotlight_missiles(),
        _lab("lab:Swamp Rend", "Swamp Rend", "Болото накладывает Rend Armor (урон Poison Swamp)",
             lambda c, l: c.attack_disso or not _bg(c, "Poison Swamp") or not c.rend),
        _lab("lab:Death Wave Damage Amplifier", "Death Wave Damage Amplifier", "Усилитель урона Death Wave",
             lambda c, l: not _bg(c, "Death Wave")),
        _lab("lab:Missile Amplifier", "Missile Amplifier", "Нагрев ракет: урон Smart Missiles",
             lambda c, l: not _bg(c, "Smart Missiles")),
        _lab("lab:Inner Land Mine - Chrono Jump", "Inner Land Mine - Chrono Jump", "Заряженные мины: урон ILM",
             lambda c, l: not _bg(c, "Inner Land Mines") or c.base["uw:Inner Land Mines:Charged Mines"] < 0),
        _lab("lab:Ultimate Crit Mastery", "Ultimate Crit Mastery", "Мастерство Ultimate Crit: крит UW",
             lambda c, l: c.attack_disso or not _mastery_has(c, "Ultimate Crit"), cost_lab="Card Mastery"),
        _lab("lab:Assist Module Bonus - Cannon", "Assist Module Bonus - Cannon", "Бонус ассист-модуля пушки",
             lambda c, l: c.attack_disso or not c.has_assist["cannon"]),
        _lab("lab:Assist Module Substats - Cannon", "Assist Module Substats - Cannon",
             "Доля сабстатов ассист-модуля пушки", lambda c, l: c.attack_disso or not c.has_assist["cannon"]),
        _lab("lab:Assist Module Substats - Armor", "Assist Module Substats - Armor",
             "Доля сабстатов ассист-модуля брони", lambda c, l: not c.has_assist["armor"]),
        _lab("lab:Assist Module Bonus - Core", "Assist Module Bonus - Core", "Бонус ассист-модуля ядра (урон UW)",
             lambda c, l: not c.has_assist["core"]),
        _lab("lab:Assist Module Substats - Core", "Assist Module Substats - Core",
             "Доля сабстатов ассист-модуля ядра", lambda c, l: not c.has_assist["core"]),
        _lab("lab:Primary Module Bonus - Cannon", "Primary Module Bonus - Cannon",
             "Бонус основного модуля пушки (урон)", D),
        _lab("lab:Primary Module Bonus - Core", "Primary Module Bonus - Core",
             "Бонус основного модуля ядра (урон UW)"),
        _module("cannon", "Primary Module - Cannon", "Уровень модуля пушки (основной стат урона)", D),
        _module("cannon_assist", "Assist Module - Cannon", "Уровень ассист-модуля пушки",
                lambda c, l: c.attack_disso or not c.has_assist["cannon"]),
        _module("core", "Primary Module - Core", "Уровень модуля ядра (урон UW)"),
        _module("core_assist", "Assist Module - Core", "Уровень ассист-модуля ядра",
                lambda c, l: not c.has_assist["core"]),
        _lab("lab:Dissonant Echo - Attack", "Dissonant Echo - Attack", "Эхо диссонанса атаки: бонус от PB", D),
        _lab("lab:Dissonant Echo - Ultimate Weapons", "Dissonant Echo - Ultimate Weapons",
             "Эхо диссонанса UW: бонус урона UW"),
    ]


def _time_gain(p, levels, new, base, val):
    k, n = _changed(levels, new)
    if k == "lab:Primary Module Bonus - Cannon":
        # eDamage!ID quirk: plain (1+(L+1)%)/(1+L%) instead of the module bonus change
        lvl = levels[k]
        return (1 + (lvl + n) / 100) / (1 + lvl / 100) - 1
    return val / base - 1


# ---------------------------------------------------------------------------
# eDamage Stone: columns BO:DH / GH:IA


UW_SHORT = {"Death Wave": "DW", "Chain Lightning": "CL", "Smart Missiles": "SM", "Spotlight": "SL",
            "Poison Swamp": "PS", "Inner Land Mines": "ILM", "Chrono Field": "CF"}
UW_PURPOSE = {
    "Damage": "урон", "Quantity": "количество", "Cooldown": "перезарядка", "Chance": "шанс",
    "Multiplier": "множитель урона", "Angle": "угол луча", "Duration": "длительность",
    "Speed Reduction": "замедление", "Kill Wall": "Kill Wall (UW+)", "Cover Fire": "Cover Fire (UW+)",
    "Light Range": "Light Range (UW+)", "Death Creep": "Death Creep (UW+)", "Charged Mines": "Charged Mines (UW+)",
    "Chrono Loop": "Chrono Loop (UW+)",
}


def _uwp_unlocked_on_path(c, levels):
    return sum(1 for k, v in levels.items()
               if k.startswith("uw:") and k.split(":")[2] in dc.UW_PLUS and c.base[k] == -1 and v >= 0)


def _uw_base(uw, stat):
    cid = f"uw:{uw}:{stat}"

    def step(p, levels):
        c = ctx_for(p)
        lvl = levels[cid]
        if uw == "Chrono Field":
            if not (c.ex["dmg_cf_slow"] and _bg(c, uw)):
                return None
        elif not _bg(c, uw):
            return None
        if stat == "Cooldown" and c.ex["dmg_hide_uw_cooldown"]:
            return None
        tgt = c.uw_target.get(cid)
        if tgt is not None and lvl + 1 > tgt:
            return None
        if dc.uw_stat(uw, stat, lvl + 1) == "":
            return None
        if uw == "Spotlight" and stat == "Angle" and dc.uw_stat(uw, stat, lvl) + c.sub_k["Spotlight - Angle"] >= 90:
            return None
        if uw == "Chrono Field" and stat == "Speed Reduction":
            slow = 1 / (1 - min(0.9, dc.uw_stat(uw, stat, lvl) + c.sub_k["Chrono Field - Speed Reduction"]))
            if slow >= 10:
                return None
        cost = dc.uw_cost(uw, stat, lvl + 1)
        if not cost:
            return None
        return 1, Cost(stones=cost)

    return Candidate(cid, f"{UW_SHORT[uw]} {stat}", "uw", f"{uw}: {UW_PURPOSE[stat]}", step)


def _uw_plus(uw, stat, need_nine=True):
    """UW+ stats with EPP_BEST_ROI_OVER_NEXT_LEVELS lookahead (GK, GR, GV, GZ, HD).

    Locked: tiers up to AX37+1 ahead are tried (unlock cost from the UW+ unlock
    table, then the stat costs); unlocked: just the next level. The candidate
    returns the number of levels of the best tier.
    """
    cid = f"uw:{uw}:{stat}"

    def step(p, levels):
        c = ctx_for(p)
        lvl = levels[cid]
        if not _bg(c, uw):
            return None
        if need_nine and c.uw_count <= 8:
            return None
        tgt = c.uw_target.get(cid)
        if tgt is not None and lvl + 1 > tgt:
            return None
        if dc.uw_stat(uw, stat, lvl + 1) == "":
            return None
        cur = lvl + 2
        look = max(1, int(c.ex["dmg_uwp_lookahead"])) + 1 if lvl == -1 else cur + 1
        unlock = dc.uwp_unlock_cost(c.uwp_count + _uwp_unlocked_on_path(c, levels), 0) if lvl == -1 else 0
        costs, acc = [], 0.0
        for s in range(look):
            if s == 1:
                if unlock is None:
                    break
                acc += unlock
            elif s >= 2:
                cc = dc.uw_cost(uw, stat, s - 1)
                if cc is None:
                    break
                acc += cc
            costs.append(acc)
        base_v = edamage(c, levels)

        def gain(t):
            target = t - 2
            if dc.uw_stat(uw, stat, target) == "":
                return -1.0
            return edamage(c, {**levels, cid: target}) / base_v - 1

        roi, t = dc.best_roi_over_next_levels(cur, look, costs, gain)
        if t is None:
            return None
        return (t - 2) - lvl, Cost(stones=costs[t - 1] - costs[cur - 1])

    return Candidate(cid, f"{UW_SHORT[uw]} {stat}", "uw_plus", f"{uw}: {UW_PURPOSE[stat]}", step)


def _chrono_loop():
    cid = "uw:Chrono Field:Chrono Loop"

    def step(p, levels):
        c = ctx_for(p)
        lvl = levels[cid]
        if not (c.ex["dmg_cf_slow"] and _bg(c, "Chrono Field")) or c.uw_count <= 8:
            return None
        tgt = c.uw_target.get(cid)
        if tgt is not None and lvl + 1 > tgt:
            return None
        if dc.uw_stat("Chrono Field", "Chrono Loop", lvl + 1) == "":
            return None
        if lvl == -1:
            cost = dc.uwp_unlock_cost(c.uwp_count + _uwp_unlocked_on_path(c, levels), 0)
        else:
            cost = dc.uw_cost("Chrono Field", "Chrono Loop", lvl + 1)
        if not cost:
            return None
        return 1, Cost(stones=cost)

    return Candidate(cid, "CF Chrono Loop", "uw_plus", "Chrono Field: Chrono Loop (UW+), замедление", step)


MASTERY_COST = {"Damage": 750, "Demon Mode": 1000, "Attack Speed": 750, "Critical Chance": 750, "Range": 750,
                "Super Tower": 1000, "Ultimate Crit": 750}
MASTERY_PURPOSE = {
    "Damage": "Открыть мастерство карты Damage", "Demon Mode": "Открыть мастерство Demon Mode",
    "Attack Speed": "Открыть мастерство скорости атаки", "Critical Chance": "Открыть мастерство крит. шанса",
    "Range": "Открыть мастерство дальности", "Super Tower": "Открыть мастерство Super Tower",
    "Ultimate Crit": "Открыть мастерство Ultimate Crit",
}


def _mastery_unlock(card):
    """HG:HM: unlock a card mastery for stones; an unowned mastery counts at the
    'reachable' level AX45 (average of owned mastery labs)."""
    cid = f"mastery:{card}"

    def step(p, levels):
        c = ctx_for(p)
        if levels[cid] >= 1 or c.card_mastery_owned[card]:
            return None
        act = c.card(card)[0]
        if not act or (card != "Demon Mode" and not c.cards_on):
            return None
        return 1, Cost(stones=MASTERY_COST[card])

    return Candidate(cid, f"{card} Mastery", "card_mastery", MASTERY_PURPOSE[card], step, lambda p: 1)


TIER_SLOT = {"Amplifying Strike": "cannon", "Dimension Core": "core", "Project Funding": "generator",
             "Infinity Threshold": "generator", "Astral Deliverance": "cannon", "Being Annihilator": "cannon",
             "Tactical Barrage": "core", "Anti-Cube Portal": "armor", "Space Displacer": "armor"}
COST_FROM_EPIC = [0, 1000, 2200, 3600]


def _unique_tier(effect):
    """HN:HV: raise the rarity of an assist module's unique effect (Epic=1..Ancestral=4)."""
    cid = f"tier:{effect}"
    slot = TIER_SLOT[effect]

    def step(p, levels):
        c = ctx_for(p)
        if c.uprim[effect] > 0 or not c.has_assist[slot]:
            return None
        start = c.base[cid]
        if start == 0 or start >= 4:
            return None
        cur = levels[cid]
        base_v = edamage(c, levels)
        roi, t = dc.best_roi_over_next_levels(
            cur, 4, COST_FROM_EPIC, lambda t: edamage(c, {**levels, cid: t}) / base_v - 1)
        if t is None:
            return None
        return t - cur, Cost(stones=COST_FROM_EPIC[t - 1] - COST_FROM_EPIC[cur - 1])

    return Candidate(cid, effect, "module", f"Редкость уникального эффекта ассист-модуля: {effect}", step,
                     lambda p: 4)


def _assist_stone(key, title, purpose, slot, mx, hide=None, qty=None, lab_name=None):
    """Assist bonus (HW/HZ) and substat (HX/HY/IA) stone levels; cost (L+1)*3+12.

    `qty` (substats of the assist module) enables EPP_ASSIST_SUBSTAT_BEST_ROI:
    best of the next level and the next quantity breakpoint within 5 levels.
    """
    cid = f"assist:{key}"

    def step(p, levels):
        c = ctx_for(p)
        lvl = levels[cid]
        if not c.has_assist[slot] or (hide and hide(c)) or lvl >= mx:
            return None
        if qty is None:
            return 1, Cost(stones=(lvl + 1) * 3 + 12)
        lab = c.L(lab_name)
        asub = {**c.asub_c, **c.asub_k}

        def q(level):
            cap = dc.assist_cap(True, level, lab)
            return sum(math.floor(asub.get(n, 0.0) * cap) for n in qty)
        base_v = edamage(c, levels)
        stone = lambda t: 3 * (t * (t + 1) - lvl * (lvl + 1)) / 2 + 12 * (t - lvl)
        cands = [lvl + 1]
        q0 = q(lvl)
        for t in range(lvl + 1, min(mx, lvl + 5) + 1):
            if q(t) != q0:
                cands.append(t)
                break
        best = None
        for t in cands:
            roi = (edamage(c, {**levels, cid: t}) / base_v - 1) / stone(t)
            if best is None or roi > best[0]:
                best = (roi, t)
        return best[1] - lvl, Cost(stones=stone(best[1]))

    return Candidate(cid, title, "module", purpose, step, lambda p: mx)


def stone_candidates():
    out = []
    for uw, stats in dc.UW_STATS.items():
        for st in stats:
            if st == "Chrono Loop":
                out.append(_chrono_loop())
            elif st in dc.UW_PLUS:
                # GK (Kill Wall) has no "more than 8 UWs owned" condition, the other UW+ do
                out.append(_uw_plus(uw, st, need_nine=(st != "Kill Wall")))
            else:
                out.append(_uw_base(uw, st))
    out += [_mastery_unlock(n) for n in dc.MASTERY_CARDS]
    out += [_unique_tier(e) for e in TIER_SLOT]
    D = lambda c: c.attack_disso
    out += [
        _assist_stone("cannon_bonus", "Assist Module Bonus - Cannon", "Бонус ассист-модуля пушки (камни)",
                      "cannon", 99, D),
        _assist_stone("cannon_sub", "Assist Module Substat - Cannon", "Доля сабстатов ассист-модуля пушки (камни)",
                      "cannon", 69, D, qty=["Multishot Targets", "Bounce Shot Targets"],
                      lab_name="Assist Module Substats - Cannon"),
        _assist_stone("armor_sub", "Assist Module Substat - Armor", "Доля сабстатов ассист-модуля брони (камни)",
                      "armor", 69),
        _assist_stone("core_bonus", "Assist Module Bonus - Core", "Бонус ассист-модуля ядра (камни)", "core", 99),
        _assist_stone("core_sub", "Assist Module Substat - Core", "Доля сабстатов ассист-модуля ядра (камни)",
                      "core", 69, qty=["Death Wave - Quantity", "Smart Missiles - Quantity",
                                       "Chain Lightning - Quantity", "Inner Land Mines - Quantity"],
                      lab_name="Assist Module Substats - Core"),
    ]
    return out


# ---------------------------------------------------------------------------
# eDamage Keys: columns BO:CG / EL:FF


KEYS_PURPOSE = {
    "Damage": "Урон +5%", "Cash Bonus": "Деньги для Project Funding +5%", "Critical Chance": "Крит. шанс +1%",
    "Crit Factor": "Крит. множитель +5%", "Super Crit Chance": "Шанс суперкрита +2%",
    "Super Crit Mult": "Множитель суперкрита +5%", "Attack Speed": "Скорость атаки +5%",
    "Multishot Chance": "Шанс мультивыстрела +4%", "Damage / Meter": "Урон за метр +5%",
    "Rapid Fire Chance": "Шанс скорострельности +4%", "Bounce Shot Chance": "Шанс рикошета +4%",
    "Shockwave Frequency": "Частота ударной волны -1 с", "Ultimate Damage": "Урон всех UW +5%",
    "Chain Lightning Damage": "Урон Chain Lightning +5%", "Smart Missile Damage": "Урон Smart Missiles +5%",
    "Death Wave Damage": "Урон Death Wave +5%", "Inner Land Mine Damage": "Урон Inner Land Mines +5%",
    "Swamp Damage": "Урон Poison Swamp +5%", "Spotlight Bonus": "Бонус Spotlight +5%",
}
KEYS_UW = {"Chain Lightning Damage": "Chain Lightning", "Smart Missile Damage": "Smart Missiles",
           "Death Wave Damage": "Death Wave", "Inner Land Mine Damage": "Inner Land Mines",
           "Swamp Damage": "Poison Swamp", "Spotlight Bonus": "Spotlight"}
KEYS_BULLET = {"Critical Chance", "Crit Factor", "Super Crit Chance", "Super Crit Mult", "Attack Speed",
               "Multishot Chance", "Damage / Meter", "Rapid Fire Chance", "Bounce Shot Chance", "Damage"}


def _vault(name):
    cid = f"vault:{name}"

    def step(p, levels):
        c = ctx_for(p)
        lvl = levels[cid]
        if lvl >= dc.vault_max(name):
            return None
        if name in KEYS_BULLET and c.attack_disso:
            return None
        if name == "Cash Bonus" and (c.uprim["Project Funding"] + c.uassist["Project Funding"] <= 0 or c.util_disso):
            return None
        if name == "Shockwave Frequency" and c.uprim["Anti-Cube Portal"] + c.uassist["Anti-Cube Portal"] == 0:
            return None
        if name in KEYS_UW and not _bg(c, KEYS_UW[name]):
            return None
        cost = dc.vault_cost(name, lvl + 1)
        if not cost:
            return None
        return 1, Cost(keys=cost)

    return Candidate(cid, name, "vault", KEYS_PURPOSE[name], step, lambda p: dc.vault_max(name))


def _keys_gain(p, levels, new, base, val):
    k, n = _changed(levels, new)
    c = ctx_for(p)
    if k == "vault:Critical Chance":
        # 'eDamage Keys'!DT quirk: the next level adds +1% crit chance AND +1% super crit chance
        return edamage(c, {**new, "_xscc": 0.01 * n}) / base - 1
    if k == "vault:Cash Bonus":
        # 'eDamage Keys'!EM: PF gain vs. the *initial* cash (Old does not follow the level) -- sheet quirk
        pf = c.uprim["Project Funding"] + c.uassist["Project Funding"]
        ini = c.pf_cash
        up = ini / (1 + c.base[k] * 0.05) * (1 + new[k] * 0.05)
        return (1 + pf * math.log10(up)) / (1 + pf * math.log10(ini)) - 1
    return val / base - 1


# ---------------------------------------------------------------------------


def _initial(cands):
    def init(p):
        c = ctx_for(p)
        return {x.id: c.base[x.id] for x in cands}
    return init


def _objective(p, levels):
    return edamage(ctx_for(p), levels)


def models() -> list[PathModel]:
    tc, sc, kc = time_candidates(), stone_candidates(), [_vault(n) for n in dc.VAULT_NAMES]
    return [
        PathModel(
            id="damage.time", tab="damage", title="Время и монеты", unit="days",
            level_cap=300,  # eDamage!AX23/AX24 default "All" -> 300 (modules: "1 level", in-path)
            description="Лаборатории, усиления мастерской и модули за монеты: что сильнее всего поднимет "
                        "эффективный урон (eDamage) на день лабораторий / фарма.",
            candidates=tc, initial_levels=_initial(tc), objective=_objective, objective_label="eDamage",
            metric=time_metric, gain=_time_gain),
        PathModel(
            id="damage.stones", tab="damage", title="Камни", unit="stones",
            level_cap=None,  # eDamage Stone: no "+N levels" limit input
            description="Улучшения UW, UW+, мастерства карт и ассист-модули за камни: прирост eDamage на камень.",
            candidates=sc, initial_levels=_initial(sc), objective=_objective, objective_label="eDamage"),
        PathModel(
            id="damage.keys", tab="damage", title="Ключи", unit="keys",
            level_cap=None,  # eDamage Keys: no "+N levels" limit input
            description="Улучшения хранилища (Vault) за ключи: прирост eDamage на ключ.",
            candidates=kc, initial_levels=_initial(kc), objective=_objective, objective_label="eDamage",
            gain=_keys_gain),
    ]
