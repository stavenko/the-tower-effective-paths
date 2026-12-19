"""eEcon tab: Time & Coin, Stones, Keys and Discount paths (sheets 'eEcon',
'eEcon Stones', 'eEcon Keys', 'eEcon Discount').

The objective of the first three paths is the sheet's eEcon value (eEcon!DV,
computed in econ_calc.econ_state). Inputs and PlayerState conventions are
documented in econ_calc; sheet user inputs live in settings.extra (see
econ_calc.EXTRA_DEFAULTS).
"""
from __future__ import annotations

import math
import re

from ..engine import Candidate, Cost, PathModel
from ..player import PlayerState
from . import econ_calc as C
from . import econ_data as D

# ============================================================== shared plumbing

_CACHE_ATTR = "_econ_ctx"


class _Ctx:
    """Per-run cache: inputs, start levels and memoized states."""

    def __init__(self, p: PlayerState):
        self.inp = C.EconInputs.from_player(p)
        self.x = self.inp.x
        self.base = self.inp.base_levels()
        for k in C.MASTERY_KEYS:
            self.base[f"unlock:{k}"] = 0
        self.start: dict = dict(self.base)
        self._states: dict = {}
        self._disc: dict | None = None

    def full(self, L: dict) -> dict:
        if len(L) >= len(self.base):
            return L
        m = dict(self.base)
        m.update(L)
        return m

    def state(self, L: dict) -> dict:
        key = tuple(sorted(L.items()))
        s = self._states.get(key)
        if s is None:
            if len(self._states) > 20000:
                self._states.clear()
            s = C.econ_state(self.inp, self.full(L))
            self._states[key] = s
        return s


def _ctx(p: PlayerState, fresh: bool = False) -> _Ctx:
    c = p.__dict__.get(_CACHE_ATTR)
    if c is None or fresh:
        c = _Ctx(p)
        p.__dict__[_CACHE_ATTR] = c
    return c


def _initial(p: PlayerState) -> dict:
    return dict(_ctx(p, fresh=True).base)


def _objective(p: PlayerState, L: dict) -> float:
    return _ctx(p).state(L)["eecon"]


def level_limit(text) -> int:
    """EPG_MODULE_LEVEL_LIMIT: 'None' -> 0, 'All' -> 300, '<n> level' -> n."""
    w = str(text or "").strip().split(" ")[0].lower()
    if w == "none":
        return 0
    if w == "all":
        return 300
    try:
        return int(float(w))
    except ValueError:
        return 0


def _lab_unlocked(c: _Ctx, name: str) -> bool:
    """IDS_LAB_HAS_UNLOCKED (the player's tier = highest tier with a PB in player.tier_pbs)."""
    tier, wave = D.lab_unlock(name)
    if tier is None or tier == 0:
        return True
    pbs = (c.inp.p.player or {}).get("tier_pbs") or {}
    reached = {}
    for k, v in pbs.items():
        t = int(re.sub(r"\D", "", str(k)) or 0)
        if C._f(v) > 0:
            reached[t] = C._f(v)
    top = max(reached) if reached else c.x["tier"]
    if tier < top:
        return True
    if tier == top:
        return reached.get(tier, 0) >= (wave or 0)
    return False


def _changed(Lold: dict, Lnew: dict) -> str | None:
    ch = [k for k in Lnew if Lnew[k] != Lold.get(k)]
    return ch[0] if len(ch) == 1 else None


# ============================================================== time path

def _lab_cost(c: _Ctx, cost_name: str, lvl: int) -> Cost | None:
    """LABCOST_SINGLE_ADJUSTED / LABDURATION_SINGLE_ADJUSTED of level lvl+1."""
    coins = D.dvt_lab_cost(cost_name, lvl)
    dur = D.dvt_lab_duration(cost_name, lvl + 1)
    if coins is None or dur is None:
        return None
    return Cost(coins=coins * (1 - c.x["lab_disc"]), seconds=dur / c.x["lab_speed"])


def _lab_candidate(name: str, purpose: str, cond=lambda c: True, cost_name: str | None = None) -> Candidate:
    key = f"lab:{name}"
    mx = C.LAB_MAX[name]

    def step(p, L):
        c = _ctx(p)
        if not cond(c):
            return None
        lvl = L[key]
        t = c.inp.lab_target(name)
        if lvl + 1 > (t if t is not None else mx):          # EPG_LEVEL_CHECK
            return None
        if lvl >= c.start[key] + level_limit(c.inp.extra("econ_show_labs")):   # CS37
            return None
        if C._b(c.inp.extra("econ_hide_locked_labs")) and c.start[key] == 0 and not _lab_unlocked(c, name):
            return None
        cost = _lab_cost(c, cost_name or name, lvl)
        return (1, cost) if cost else None

    kind = "card_mastery" if name.endswith("Mastery") else "lab"
    return Candidate(key, name, kind, purpose, step, lambda p, m=mx: m)


def _wsp_candidate(name: str, mx: int, threshold: float, purpose: str, cond=lambda c: True) -> Candidate:
    key = f"wsp:{name}"

    def step(p, L):
        c = _ctx(p)
        inp = c.inp
        if p.settings.cost_mode == "DO" or not cond(c) or inp.lab("Workshop Enhancements") <= 0:
            return None
        venh = inp.vault("Enhancements Discount")
        invested = sum(D.wsp_cumulative(n, inp.wsp(n) + 1, venh) for n in D.WSP_UTILITY)
        if invested <= threshold:
            return None
        lvl = L[key]
        if lvl + 1 > mx or lvl >= c.start[key] + level_limit(inp.extra("econ_show_enhancements")):
            return None
        raw = D.wsp_cost_raw(name, lvl + 1)
        if raw is None:
            return None
        coins = raw * (1 - venh * 0.025) * (1 - 0.003 * inp.lab("Enhancement Utility - Coin Discount"))
        return 1, Cost(coins=coins)

    return Candidate(key, f"{name} +", "wsplus", purpose, step, lambda p, m=mx: m)


def _module_candidate(key: str, name: str, purpose: str, cond) -> Candidate:
    def step(p, L):
        c = _ctx(p)
        if p.settings.cost_mode == "DO" or not cond(c):
            return None
        lvl = L[key]
        if lvl < 160 or lvl + 1 > 300:
            return None
        if lvl >= c.start[key] + level_limit(c.inp.extra("econ_module_levels")):
            return None
        cost = D.module_level_cost(lvl)
        if cost is None:
            return None
        return 1, Cost(coins=cost * (1 - c.x["module_disc"]))

    return Candidate(key, name, "module", purpose, step, lambda p: 300)


_QUIRK_LABS = ("lab:Wave Skip Mastery", "lab:Intro Sprint Mastery", "lab:Wave Accelerator Mastery")


def _time_gain(p, Lold, Lnew, base, val):
    """Generic new/old - 1, plus the ROI quirks of eEcon!EI/EJ/EK (extra econ_sheet_quirks)."""
    c = _ctx(p)
    k = _changed(Lold, Lnew)
    if not c.x["quirks"] or k not in _QUIRK_LABS:
        return val / base - 1
    x = c.x
    s_new = c.state(Lnew)
    L = c.full(Lnew)
    if k == "lab:Wave Skip Mastery":
        # EI: New FUP gets the Wave Skip card (BA36/AX36) instead of the Free Upgrades card.
        bq = C.bh_digestor(c.inp, L, s_new["ws_fup"], card=(x["card_ws"], x["ax_ws"]), at6=s_new["at6"])
        return val * (bq / s_new["bhdig"]) / base - 1
    # EJ/EK: the WS term is gated by $AP$32 (GT duration, i.e. GT owned) instead of the WS card.
    fl = C.flags(c.inp, L)
    lw = L["lab:Wave Skip Mastery"]
    ex = D.ws_expected(x["card_ws"], x["card_ws_lvl"], fl["ba37"], lw)
    wave_q = C.wave_boost(c.inp, lw, L["lab:Intro Sprint Mastery"], L["lab:Wave Accelerator Mastery"], fl=fl,
                          ws_override=lambda wam, isd: ex * (wam - isd) if x["has_gt"] else 0.0)
    return val * (wave_q / s_new["wave"]) / base - 1


def _has(k):
    return lambda c: bool(c.x[k])


def _time_model() -> PathModel:
    cands = [
        _lab_candidate("Coins / Kill Bonus", "Монеты за убийство: +2% к базовому Coins/Kill за уровень."),
        _lab_candidate("Recovery Package Chance", "Шанс аптечки: с Galaxy Compressor сокращает кулдауны UW.",
                       lambda c: c.x["ap7"] + c.x["at7"] != 0),
        _lab_candidate("Dissonant Echo - Utility", "Dissonant Echo: множитель монет от рекордов (PB) на других тирах."),
        _lab_candidate("Golden Tower Bonus", "Множитель Golden Tower: больше монет во время GT.", _has("has_gt")),
        _lab_candidate("Golden Tower Duration", "Длительность Golden Tower: дольше действует множитель монет.",
                       _has("has_gt")),
        _lab_candidate("Death Wave Coin Bonus", "Бонус монет Death Wave.", _has("has_dw")),
        _lab_candidate("Black Hole Coin Bonus", "Бонус монет Black Hole.", _has("has_bh")),
        _lab_candidate("Spotlight Coin Bonus", "Бонус монет Spotlight.", _has("has_sl")),
        _lab_candidate("Coins Mastery", "Мастерство карты Coins: +3% монет за уровень.", _has("ba33"), "Card Mastery"),
        _lab_candidate("Extra Orb Mastery", "Мастерство Extra Orb: бонус монет за помеченных орбами врагов.",
                       _has("ba35"), "Card Mastery"),
        _lab_candidate("Wave Skip Mastery", "Мастерство Wave Skip: больше пропусков волн и бесплатных улучшений.",
                       _has("ba37"), "Card Mastery"),
        _lab_candidate("Intro Sprint Mastery", "Мастерство Intro Sprint: быстрее стартовые волны.",
                       _has("ba39"), "Card Mastery"),
        _lab_candidate("Wave Accelerator Mastery", "Мастерство Wave Accelerator: короче волны, больше волн в час.",
                       _has("ba42"), "Card Mastery"),
        _lab_candidate("Standard Perks Bonus", "Усиливает перки All Coin Bonus и Free Upgrade Chance.",
                       lambda c: c.x["perks_on"] and (c.x["perk_coin"] or c.x["perk_fu"])),
        _lab_candidate("Improve Trade-off Perks", "Усиливает перк Coins / - Health.",
                       lambda c: c.x["perks_on"] and c.x["perk_cto"]),
        _lab_candidate("Gold Bot - Duration", "Длительность Golden Bot: дольше бонус монет.", _has("has_gb")),
        _lab_candidate("Assist Module Substats - Generator", "Сабстаты ассист-модуля Generator (монеты, FU).",
                       _has("has_gen_assist")),
        _lab_candidate("Assist Module Substats - Core", "Сабстаты ассист-модуля Core (параметры UW).",
                       _has("has_core_assist")),
        _lab_candidate("Assist Module Bonus - Generator", "Основной бонус ассист-модуля Generator.",
                       _has("has_gen_assist")),
        _lab_candidate("Primary Module Bonus - Generator", "Основной бонус модуля Generator (множитель монет)."),
        _wsp_candidate("Coin Bonus", 300, 5e10, "Enhancement Coin Bonus +: множитель Coins/Kill (в квадрате)."),
        _wsp_candidate("Free Upgrades", 150, 5e12, "Enhancement Free Upgrades +: больше бесплатных улучшений "
                       "(для BH Digestor).", lambda c: c.x["ap6"] + c.x["at6"] != 0),
        _module_candidate("mod:gen", "Generator Module Level",
                          "Уровень основного модуля Generator: выше множитель монет.",
                          lambda c: bool(c.x["gen_rarity"])),
        _module_candidate("mod:gen_assist", "Generator Assist Module Level",
                          "Уровень ассист-модуля Generator: выше множитель монет.", _has("has_gen_assist")),
    ]
    return PathModel(
        id="econ.time", tab="econ", title="Время и монеты", unit="days",
        level_cap=10,  # eEcon!CS37 default: +10 levels per upgrade
        description="Лабы, мастерства, WS+ и модули с лучшим приростом eEcon на день (длительность лабы "
                    "+ время фарма монет), как на листе eEcon.",
        candidates=cands, initial_levels=_initial, objective=_objective,
        objective_label="eEcon", gain=_time_gain)


# ============================================================== stones path

UW_STATS = [
    # key, uw, DVT stat, title, purpose, owner flag
    ("uw:gt_mult", "Golden Tower", "Multiplier", "GT Bonus", "Множитель монет Golden Tower.", "has_gt"),
    ("uw:gt_dur", "Golden Tower", "Duration", "GT Duration", "Длительность Golden Tower.", "has_gt"),
    ("uw:gt_cd", "Golden Tower", "Cooldown", "GT Cooldown", "Кулдаун Golden Tower: чаще срабатывает.", "has_gt"),
    ("uw:bh_dur", "Black Hole", "Duration", "BH Duration", "Длительность Black Hole (бонус монет BH).", "has_bh"),
    ("uw:bh_cd", "Black Hole", "Cooldown", "BH Cooldown", "Кулдаун Black Hole.", "has_bh"),
    ("uw:dw_qty", "Death Wave", "Quantity", "DW Quantity", "Количество волн Death Wave (бонус монет DW).",
     "has_dw"),
    ("uw:dw_cd", "Death Wave", "Cooldown", "DW Cooldown", "Кулдаун Death Wave.", "has_dw"),
    ("uw:sl_angle", "Spotlight", "Angle", "SL Angle", "Угол Spotlight: больше врагов с бонусом монет.", "has_sl"),
    ("uw:sl_qty", "Spotlight", "Quantity", "SL Quantity", "Количество лучей Spotlight.", "has_sl"),
]


def _uw_target(c: _Ctx, uw: str, stat: str):
    """EPG_UW_TARGET_LEVEL: uw_targets[uw][stat] (-1 = keep locked); None = no target."""
    if C._b(c.inp.extra("econ_ignore_uw_targets")):
        return None
    t = (c.inp.p.uw_targets.get(uw) or {}).get(stat)
    if t in (None, ""):
        return None
    if isinstance(t, str) and t.lower().startswith("lo"):
        return -1
    return C._i(t)


def _uw_candidate(key, uw, stat, title, purpose, flag) -> Candidate:
    def step(p, L):
        c = _ctx(p)
        if not c.x[flag]:
            return None
        if stat == "Cooldown" and C._b(c.inp.extra("econ_keep_uw_cd_synced")):
            return None
        if uw == "Black Hole" and c.inp.lab("Black Hole Coin Bonus") == 0:
            return None
        if uw == "Spotlight" and c.inp.lab("Spotlight Coin Bonus") == 0:
            return None
        lvl = L[key]
        t = _uw_target(c, uw, stat)
        if t is not None and lvl + 1 > t:
            return None
        if key == "uw:gt_dur" and L["uw:gt_gc"] < 0:
            s = c.state(L)
            if s["gtd"] >= s["gtc"]:     # permanent GT without Golden Combo
                return None
        cost = D.uw_cost(uw, stat, lvl + 1)
        if not isinstance(cost, (int, float)):
            return None
        return 1, Cost(stones=float(cost))

    return Candidate(key, title, "uw", purpose, step)


def _gc_targets(c: _Ctx, L: dict):
    """Golden Combo lookahead (EPP_BEST_ROI_OVER_NEXT_LEVELS): [(level, stones from now)].
    Level -1 = GT+ locked; reaching level 0 costs the next UW+ unlock."""
    x = c.x
    if not x["has_gt"] or x["uws_unlocked"] <= 8:
        return []
    g = L["uw:gt_gc"]
    t = _uw_target(c, "Golden Tower", "Golden Combo")
    look = int(c.inp.extra("econ_uwp_lookahead")) + 1 if g < 0 else 1
    out, cum = [], 0.0
    for lv in range(g + 1, g + look + 1):
        if t is not None and lv > t:
            break
        if lv == 0:
            cst = D.next_uwp_cost(x["uwp_unlocked"])
        else:
            cst = D.uw_cost("Golden Tower", "Golden Combo", lv)
        if not isinstance(cst, (int, float)):
            break
        cum += cst
        out.append((lv, cum))
    return out


def _gc_step(p, L):
    tg = _gc_targets(_ctx(p), L)
    return (1, Cost(stones=tg[0][1])) if tg else None


UNIQUE = [
    ("tier:bhd", "BH Digestor (ассист)", "Редкость Black Hole Digestor в ассисте: больше бесплатных "
     "улучшений за волну.", "ap6", "at6"),
    ("tier:gcomp", "Galaxy Compressor (ассист)", "Редкость Galaxy Compressor в ассисте: аптечки сильнее "
     "сокращают кулдауны UW.", "ap7", "at7"),
    ("tier:mvn", "Multiverse Nexus (ассист)", "Редкость Multiverse Nexus в ассисте: синхронизирует "
     "кулдауны UW.", "ap15", "at15"),
]
UNIQUE_CUM = (0, 1000, 2200, 3600)     # Epic, Legendary, Mythic, Ancestral


def _unique_step(key, prim, ass):
    def step(p, L):
        c = _ctx(p)
        if c.x[prim] != 0 or c.x[ass] == 0:
            return None
        cur = L[key]
        if cur <= 0 or cur >= 4:
            return None
        return 1, Cost(stones=float(UNIQUE_CUM[cur] - UNIQUE_CUM[cur - 1]))
    return step


def _assist_step(key, mx, cond):
    def step(p, L):
        c = _ctx(p)
        lvl = L[key]
        if not cond(c) or lvl + 1 > mx:
            return None
        return 1, Cost(stones=12 + (lvl + 1) * 3)
    return step


def _uwcd_step(p, L):
    """'UW CD' (eEcon Stones!EB): lower the longest of GT/BH/DW cooldowns together."""
    c = _ctx(p)
    x = c.x
    if not C._b(c.inp.extra("econ_keep_uw_cd_synced")):
        return None
    cc = C.uw_cd_max(c.inp, L)
    if cc < 110:
        return None
    gt, bh, dw = C.uw_cd_sync_levels(c.inp, L)
    tot = 0.0
    for has, uw, lv, base in ((x["has_gt"], "Golden Tower", gt, 300), (x["has_bh"], "Black Hole", bh, 200),
                              (x["has_dw"], "Death Wave", dw, 300)):
        if has and base - 10 * lv == cc:
            cst = D.uw_cost(uw, "Cooldown", lv + 1)
            if not isinstance(cst, (int, float)):
                return None
            tot += cst
    return (1, Cost(stones=tot)) if tot > 0 else None


MASTERY_UNLOCKS = [
    ("coins", "Coins Mastery (открыть)", 1250, "Открыть мастерство карты Coins: +3% монет и выше."),
    ("eo", "Extra Orb Mastery (открыть)", 750, "Открыть мастерство Extra Orb: бонус монет за помеченных врагов."),
    ("ws", "Wave Skip Mastery (открыть)", 1000, "Открыть мастерство Wave Skip: больше пропусков волн."),
    ("is", "Intro Sprint Mastery (открыть)", 1250, "Открыть мастерство Intro Sprint: быстрее стартовые волны."),
    ("wa", "Wave Accelerator Mastery (открыть)", 1000, "Открыть мастерство Wave Accelerator: короче волны."),
]


def _unlock_step(short, cost):
    def step(p, L):
        c = _ctx(p)
        if c.x[f"m_{short}"] or L.get(f"unlock:{short}", 0) >= 1:
            return None
        return 1, Cost(stones=float(cost))
    return step


def _unlock_gain(c: _Ctx, key: str, Lold: dict) -> float:
    """Fixed gain formulas of eEcon Stones!EI..EM (R = last digit of the reachable mastery level)."""
    x = c.x
    R = x["reach_m"]
    L = c.full(Lold)
    s = c.state(Lold)
    fl = C.flags(c.inp, L)
    lw, li, la = L["lab:Wave Skip Mastery"], L["lab:Intro Sprint Mastery"], L["lab:Wave Accelerator Mastery"]
    if key == "unlock:coins":
        return 0.03 * (1 + R)
    if key == "unlock:eo":
        return min(1, x["eo_tag"]) * 0.04 * (1 + R)
    if key == "unlock:ws":
        wsf = D.ws_fup(True, x["card_ws_lvl"], True, R)
        bq = C.bh_digestor(c.inp, L, wsf, card=(x["card_ws"], x["ax_ws"]), at6=s["at6"])
        ex = D.ws_expected(True, x["card_ws_lvl"], True, R)
        wave = C.wave_boost(c.inp, R, li, la, fl=fl, ws_override=lambda wam, isd: ex * (wam - isd))
        return bq * wave / (s["bhdig"] * s["wave"]) - 1
    if key == "unlock:is":
        return C.wave_boost(c.inp, lw, li + R, la, fl=fl, is_card=True, is_on=True) / s["wave"] - 1
    if key == "unlock:wa":
        return C.wave_boost(c.inp, lw, li, la + R, fl=fl, wa_on=True) / s["wave"] - 1
    return 0.0


def _lookahead_gain(c: _Ctx, Lold, key, targets, base) -> float:
    """Best gain/cost over the next levels, rescaled to the cost of the next single level:
    the sheet adds one level per step but ranks it by the best lookahead ROI."""
    best = -math.inf
    for lv, cum in targets:
        L2 = dict(Lold)
        L2[key] = lv
        g = c.state(L2)["eecon"] / base - 1
        if cum > 0:
            best = max(best, g / cum)
    if not targets or best <= 0:
        return -math.inf
    return best * targets[0][1]


def _stones_gain(p, Lold, Lnew, base, val):
    c = _ctx(p)
    k = _changed(Lold, Lnew)
    if k is None:
        return val / base - 1
    if k.startswith("unlock:"):
        return _unlock_gain(c, k, Lold)
    if k == "uw:gt_gc":
        return _lookahead_gain(c, Lold, k, _gc_targets(c, Lold), base)
    if k.startswith("tier:"):
        cur = Lold[k]
        tg = [(t, float(UNIQUE_CUM[t - 1] - UNIQUE_CUM[cur - 1])) for t in range(cur + 1, 5)]
        return _lookahead_gain(c, Lold, k, tg, base)
    return val / base - 1


def _stones_model() -> PathModel:
    cands = [_uw_candidate(*u) for u in UW_STATS[:3]]
    cands.append(Candidate("uw:gt_gc", "GT Golden Combo", "uw", "Golden Combo (GT+): множитель монет растёт с "
                           "каждым убийством во время GT.", _gc_step))
    cands += [_uw_candidate(*u) for u in UW_STATS[3:]]
    cands.append(Candidate("uw:cd_sync", "UW CD", "uw", "Синхронно уменьшить кулдауны GT/BH/DW на 10 с.",
                           _uwcd_step))
    cands += [
        Candidate("stone:bac", "Assist Module Bonus - Generator", "module", "Камни в бонус ассист-модуля Generator.",
                  _assist_step("stone:bac", 99, _has("has_gen_assist"))),
        Candidate("stone:sac_gen", "Assist Module Substats - Generator", "module",
                  "Камни в сабстаты ассист-модуля Generator.", _assist_step("stone:sac_gen", 69,
                                                                            _has("has_gen_assist"))),
        Candidate("stone:sac_core", "Assist Module Substats - Core", "module",
                  "Камни в сабстаты ассист-модуля Core.", _assist_step("stone:sac_core", 69,
                                                                       _has("has_core_assist"))),
    ]
    cands += [Candidate(k, title, "module", purpose, _unique_step(k, pr, a)) for k, title, purpose, pr, a in UNIQUE]
    cands += [Candidate(f"unlock:{s}", title, "card_mastery", purpose, _unlock_step(s, cost))
              for s, title, cost, purpose in MASTERY_UNLOCKS]
    return PathModel(
        id="econ.stones", tab="econ", title="Камни", unit="stones",
        level_cap=None,  # eEcon Stones: no "+N levels" limit input (UW/stone caps only)
        description="Улучшения UW, ассист-модулей и открытие мастерств с лучшим приростом eEcon на камень "
                    "(лист eEcon Stones).",
        candidates=cands, initial_levels=_initial, objective=_objective, objective_label="eEcon",
        gain=_stones_gain)


# ============================================================== keys path

VAULT = [
    ("Coins / Kill", "Vault: +5% Coins/Kill за уровень."),
    ("Free Attack Upgrade", "Vault: шанс бесплатного улучшения атаки (для BH Digestor)."),
    ("Free Defense Upgrade", "Vault: шанс бесплатного улучшения защиты (для BH Digestor)."),
    ("Free Utility Upgrade", "Vault: шанс бесплатного улучшения утилит (для BH Digestor)."),
    ("Golden Tower Bonus", "Vault: бонус Golden Tower."),
]


def _vault_step(name):
    key = f"vault:{name}"

    def step(p, L):
        lvl = L[key]
        if lvl >= D.vault_max_level(name):
            return None
        cost = D.vault_cost(name, lvl + 1)
        return (1, Cost(keys=cost)) if cost else None
    return step


def _keys_model() -> PathModel:
    return PathModel(
        id="econ.keys", tab="econ", title="Ключи", unit="keys",
        level_cap=None,  # eEcon Keys: no "+N levels" limit input
        description="Покупки в Vault за ключи с лучшим приростом eEcon на ключ (лист eEcon Keys).",
        candidates=[Candidate(f"vault:{n}", n, "vault", pu, _vault_step(n), lambda p, n=n: D.vault_max_level(n))
                    for n, pu in VAULT],
        initial_levels=_initial, objective=_objective, objective_label="eEcon")


# ============================================================== discount path

DISCOUNT_LABS = [
    # lab, category, discount per level, max level, purpose
    ("Workshop Utility Discount", "WS", 0.005, 99, "Скидка на улучшения Workshop (Utility)."),
    ("Labs Coin Discount", "Laboratory", 0.003, 99,
     "Скидка на стоимость лаб: экономит монеты на всех оставшихся исследованиях."),
    ("Enhancement Attack - Coin Discount", "Attack", 0.003, 100, "Скидка на Enhancements атаки (ретроактивная)."),
    ("Enhancement Defense - Coin Discount", "Defense", 0.003, 100,
     "Скидка на Enhancements защиты (ретроактивная)."),
    ("Enhancement Utility - Coin Discount", "Utility", 0.003, 100,
     "Скидка на Enhancements утилит (ретроактивная)."),
    ("Module Coin Cost", "Module", 0.01, 30, "Скидка на прокачку модулей за монеты (ретроактивная)."),
]
_CAT_ORDER = ("Attack", "Defense", "Utility", "Module", "Laboratory")    # IFS order of eEcon Discount!CN

# DVT_Laboratory_Unlock sheet rows per category (EPC_LAB_DISCOUNT); anything else = "All Labs"
LAB_CATEGORIES = {
    "Main Researches": [(2, 23)], "Attack": [(24, 32)], "Defense": [(33, 48)], "Utility": [(49, 60)],
    "Ultimate Weapons": [(61, 99)], "Cards": [(100, 108), (180, 211)], "Perks": [(109, 117)],
    "Bots": [(118, 127)], "Enemies": [(128, 155)], "Modules": [(156, 175)], "Battle Condition": [(212, 231)],
}


def _disc_bases(c: _Ctx) -> dict:
    """Coins each discount applies to (CA/L5..L7/CE at level 0)."""
    if c._disc is not None:
        return c._disc
    inp = c.inp
    rows = D.lab_unlock_rows()
    cat = str(inp.extra("econ_discount_category"))
    idx = [i for a, b in LAB_CATEGORIES[cat] for i in range(a - 2, b - 1)] if cat in LAB_CATEGORIES \
        else range(len(rows))
    labs = 0.0
    for i in idx:
        if i >= len(rows) or not isinstance(rows[i][0], str) or not rows[i][0].strip():
            continue
        n = rows[i][0]
        labs += D.ep_lab_total_cost("Card Mastery" if "Mastery" in n else n, inp.lab(n))
    venh = inp.vault("Enhancements Discount")
    grp = {g: sum(D.wsp_cumulative(n, inp.wsp(n) + 1, venh) for n in names)
           for g, names in (("Attack", D.WSP_ATTACK), ("Defense", D.WSP_DEFENSE), ("Utility", D.WSP_UTILITY))}
    mods = 0.0
    for kind in ("cannon", "armor", "generator", "core"):
        m = inp.p.modules.get(kind) or {}
        mods += D.module_invested_sum(C._i(m.get("level", 0)))
        mods += D.module_invested_sum(C._i((m.get("assist") or {}).get("level", 0)))
    c._disc = {"Laboratory": labs, "Module": mods, **grp}
    return c._disc


def _disc_days(name: str, lvl: int, c: _Ctx) -> float | None:
    """LABDURATION_SINGLE_ADJUSTED(name, lvl+1) in days."""
    s = D.dvt_lab_duration(name, lvl + 1)
    return None if s is None else s / c.x["lab_speed"] / 86400.0


def _disc_level_ok(c: _Ctx, name: str, mx: int, lvl: int) -> bool:
    t = c.inp.lab_target(name)
    return lvl + 1 <= (t if t is not None else mx)


def _disc_priority(c: _Ctx, L: dict) -> str:
    """eEcon Discount!CN: category with the largest absolute coin saving per lab day."""
    bases = _disc_bases(c)
    gains = {}
    for name, cat, d, mx, _ in DISCOUNT_LABS[1:]:
        lvl = L[f"lab:{name}"]
        if not _disc_level_ok(c, name, mx, lvl):
            gains[cat] = None if cat == "Attack" else 0.0     # GainA is blank, the others 0
            continue
        days = _disc_days(name, lvl, c)
        gains[cat] = bases[cat] * d / days if days else 0.0
    vals = [g for g in gains.values() if g is not None]
    if not vals:
        return ""
    mx = max(vals)
    return next(cat for cat in _CAT_ORDER if gains.get(cat) is not None and gains[cat] == mx)


def _disc_step(name, cat, mx):
    key = f"lab:{name}"

    def step(p, L):
        c = _ctx(p)
        inp = c.inp
        if C._b(inp.extra("econ_hide_retroactive_discounts")) and cat != "Laboratory":
            return None
        if not _disc_level_ok(c, name, mx, c.start[key]):
            return None
        if C._b(inp.extra("econ_hide_locked_labs")) and not _lab_unlocked(c, name):
            return None
        lvl = L[key]
        if not _disc_level_ok(c, name, mx, lvl):
            return None
        if cat != "WS" and (_disc_priority(c, L) != cat or _disc_bases(c)[cat] <= 0):
            return None
        dur = D.dvt_lab_duration(name, lvl + 1)
        if dur is None:
            return None
        coins = D.dvt_lab_cost(name, lvl) or 0.0
        return 1, Cost(coins=coins * (1 - c.x["lab_disc"]), seconds=dur / c.x["lab_speed"])
    return step


def _disc_objective(p: PlayerState, L: dict) -> float:
    """Product of 1/(1-discount): its ratio equals the sheet's Old/New - 1 (New/Old - 1 for WS)."""
    v = 1.0
    for name, _cat, d, _mx, _ in DISCOUNT_LABS:
        v /= 1 - d * L.get(f"lab:{name}", 0)
    return v


def _disc_initial(p: PlayerState) -> dict:
    c = _ctx(p, fresh=True)
    return {f"lab:{n}": c.base.get(f"lab:{n}", c.inp.lab(n)) for n, *_ in DISCOUNT_LABS}


def _disc_metric(p: PlayerState, c: Cost) -> float:
    """The sheet divides by the lab duration only (no coins, no speed-up)."""
    return c.seconds / 86400.0


def _discount_model() -> PathModel:
    return PathModel(
        id="econ.discount", tab="econ", title="Скидки", unit="days",
        level_cap=None,  # eEcon Discount: no "+N levels" limit input (lab max / targets only)
        description="Лабы-скидки с лучшей долей сэкономленных монет на день исследования "
                    "(лист eEcon Discount).",
        candidates=[Candidate(f"lab:{n}", n, "lab", pu, _disc_step(n, cat, mx), lambda p, m=mx: m)
                    for n, cat, _d, mx, pu in DISCOUNT_LABS],
        initial_levels=_disc_initial, objective=_disc_objective, objective_label="Скидка (×)",
        metric=_disc_metric)


def models() -> list[PathModel]:
    return [_time_model(), _stones_model(), _keys_model(), _discount_model()]
