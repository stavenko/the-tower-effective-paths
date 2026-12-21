"""Tab "Здоровье": port of the sheets eHP, eHP Stone, eHP Keys and eRegen.

Each path keeps the sheet's candidate order (leftmost wins ties), its
objective (eHP = EPH_EHP, or Wall eRegen = HealthRegen x WallRegen), its
costs (with discounts) and its exclusion rules. Inputs that never change
along a path are read once into HpInputs and carried in levels["_ctx"].
"""
from __future__ import annotations

import math

from ..engine import Candidate, Cost, PathModel
from ..player import PlayerState
from . import hp_common as hc
from .hp_common import HpInputs

CTX = "_ctx"
NAN = float("nan")

# ----------------------------------------------------------------- ids
H, DA, DP = "lab:Health", "lab:Defense Absolute", "lab:Defense %"
WH, WF, RPM = "lab:Wall Health", "lab:Wall Fortification", "lab:Recovery Package Max"
SPB, ITO = "lab:Standard Perks Bonus", "lab:Improve Trade-off Perks"
CF, DWH, CT = "lab:Chrono Field Reduction %", "lab:Death Wave Health", "lab:Chain Thunder"
HM, EDM = "lab:Health Mastery", "lab:Extra Defense Mastery"
AMSA = "lab:Assist Module Substats - Armor"
AMSG = "lab:Assist Module Substats - Generator"
AMSC = "lab:Assist Module Substats - Core"
AMBA, PMBA = "lab:Assist Module Bonus - Armor", "lab:Primary Module Bonus - Armor"
DE = "lab:Dissonant Echo - Defense"
WSP_H, WSP_DA, WSP_W, WSP_RP = "wsp:Health", "wsp:Defense Absolute", "wsp:Wall Health", "wsp:Recovery Package"
MOD, MODA = "mod:Primary Module - Armor", "mod:Assist Module - Armor"
HR, WR, HRM, SWM, WSP_HR = ("lab:Health Regen", "lab:Wall Regen", "lab:Health Regen Mastery",
                            "lab:Second Wind Mastery", "wsp:Health Regen")
S_AMSA, S_AMSG, S_AMSC, S_AMBA = "stone:ams_armor", "stone:ams_generator", "stone:ams_core", "stone:amb_armor"
U_HM, U_EDM = "unlock:Health Mastery", "unlock:Extra Defense Mastery"
D_BLOCK, D_AMP, D_CD, D_PRES = "uw:Dome Block", "uw:Dome Amplification", "uw:Dome Cooldown", "uwp:Dome Preservation"
V_H, V_DA, V_DP, V_MR = "vault:Health", "vault:Defense Absolute", "vault:Defense %", "vault:Max Recovery"


def _lab(cid: str) -> str:
    return cid.split(":", 1)[1]


def _ctx(p: PlayerState, L: dict) -> HpInputs:
    c = L.get(CTX)
    return c if c is not None else HpInputs.from_player(p)


def _changed(L: dict, new: dict):
    return next((k for k in new if k != CTX and new[k] != L.get(k)), None)


# =================================================================== eHP
# levels: lab/WS+/module levels of the time path (eHP!BV:CT)

def _time_initial(p: PlayerState) -> dict:
    inp = HpInputs.from_player(p)
    L = {CTX: inp}
    for cid in (H, DA, DP, WH, WF, RPM, SPB, ITO, CF, DWH, CT, HM, EDM, AMSA, AMSG, AMSC, AMBA, PMBA, DE):
        L[cid] = inp.lab(_lab(cid))
    L[WSP_H] = inp.wsp["Health"]
    L[WSP_DA] = inp.wsp["Defense Absolute"]
    L[WSP_W] = inp.wsp["Wall Health"]
    L[WSP_RP] = inp.wsp["Recovery Package"]
    L[MOD] = inp.armor.level
    L[MODA] = inp.armor.assist_level
    inp.start = {k: v for k, v in L.items() if k != CTX}
    return L


def _disco(inp: HpInputs, lvl: int) -> float:
    return hc.ttg_dissonant_boost(inp.disco_pb, inp.disco_pbs, lvl)


def _def_pct(inp: HpInputs, L: dict) -> float:
    a = inp.armor
    return hc.eph_def_pct(inp.ws["Defense %"], L[DP], inp.has_card("Extra Defense"),
                          inp.card["Extra Defense"][1], inp.mastery_on("Extra Defense"), L[EDM],
                          a.assist_substat_stone, L[AMSA], a.subs.get("Defense %", 0.0),
                          a.assist_subs.get("Defense %", 0.0), inp.perk_on("def_pct"), L[SPB],
                          inp.relic["Defense %"], inp.vault["Defense %"] * 0.005)


def _armor_stats(inp: HpInputs, L: dict):
    a = inp.armor
    return hc.modstat("armor", a.rarity, L[MOD]), hc.modstat("armor", a.assist_rarity, L[MODA])


def _ehp(inp: HpInputs, L: dict) -> float:
    """eHP!DJ = EPH_EHP(CY, CZ, DA, DC, DD, DE, DI)."""
    a, g = inp.armor, inp.gen
    health = hc.eph_health(inp.ws["Health"], L[H], inp.has_card("Health"), inp.card["Health"][1],
                           inp.mastery_on("Health"), L[HM], L[WSP_H], inp.perk_on("max_health"), L[SPB],
                           inp.perk_on("cto"), inp.perk_on("rto"), inp.relic["Health"],
                           inp.vault["Health"] * 0.05, inp.dw_owned, L[DWH], _disco(inp, L[DE]))
    prim, ass = _armor_stats(inp, L)
    mod = hc.epg_module_bonus(prim, L[PMBA], a.has_assist, ass, a.assist_bonus_stone, L[AMBA])
    dabs = hc.eph_dabs(inp.ws["Defense Absolute"], L[DA], inp.has_card("Fortress"), inp.card["Fortress"][1],
                       a.assist_substat_stone, L[AMSA], a.subs.get("Defense Absolute", 0.0),
                       a.assist_subs.get("Defense Absolute", 0.0), L[WSP_DA], inp.perk_on("dabs"), L[SPB],
                       inp.relic["Defense Absolute"], inp.vault["Defense Absolute"] * 0.05) * inp.enemies
    defp = 1 / (1 - _def_pct(inp, L))
    wall = hc.eph_wall_health(inp.ws["Wall Health"], L[WH], a.assist_substat_stone, L[AMSA],
                              a.subs.get("Wall Health", 0.0), a.assist_subs.get("Wall Health", 0.0),
                              L[WSP_W], inp.sf_prim, inp.sf_ass, L[WF]) if inp.wall else 0.0
    pkg = hc.eph_max_rcvr(inp.ws["Max Recovery"], L[RPM], g.assist_substat_stone, L[AMSG],
                          g.subs.get("Max Recovery", 0.0), g.assist_subs.get("Max Recovery", 0.0),
                          L[WSP_RP], inp.vault["Max Recovery"] * 0.2) if inp.recovery else 0.0
    to = 1 / (1 - (0.5 * (1 + 0.01 * L[ITO]) if inp.perk_on("ito_dmg") else 0))
    cf = 1 / (1 - (0.10 + 0.005 * L[CF] if inp.chrono else 0))
    ct = 1 / (1 - (min(inp.cl_share / 6 * 10, 0.03 * L[CT]) if inp.chain_thunder else 0))
    dome = 1.0
    if inp.dome_owned:
        f = hc.epg_assist_sub_cap(inp.core_has_assist, inp.core.assist_substat_stone, L[AMSC])
        dome = hc.dome_multiplier(inp, *inp.dome_levels, max(inp.dome_pres, 0), f)
    return hc.eph_ehp(health, mod, dabs, wall, pkg, to, defp * cf * ct * dome)


def _wsp_spent(inp: HpInputs, L: dict) -> float:
    """eHP!DK: coins spent on WS+ (unlock thresholds of DefAbs+/Wall+/Recovery+)."""
    return (hc.wsp_cost_cumulative("Health", L[WSP_H] + 1, inp)
            + hc.wsp_cost_cumulative("Defense Absolute", L[WSP_DA] + 1, inp)
            + hc.wsp_cost_cumulative("Wall Health", L[WSP_W] + 1, inp)
            + inp.wsp_spent_const)


def _time_lab_step(cid: str, hidden, cost_name: str | None = None, extra=None):
    """Lab candidate of the time path: sheet rules "start+limit<=lvl",
    hide flag (row 2, evaluated on the start levels) and EPG_LEVEL_CHECK."""
    lab = _lab(cid)

    def step(p: PlayerState, L: dict):
        inp = _ctx(p, L)
        lvl = L[cid]
        if inp.start[cid] + inp.lab_limit <= lvl:
            return None
        if hidden(inp) or inp.lab_blocked(lab, lvl + 1):
            return None
        if extra and extra(inp, L):
            return None
        st = hc.lab_step(inp, lab, lvl, cost_name)
        if st is None:
            return None
        return 1, Cost(coins=st[0], seconds=st[1])
    return step


def _wsp_step(cid: str, name: str, hidden):
    def step(p: PlayerState, L: dict):
        inp = _ctx(p, L)
        lvl = L[cid]
        if not inp.we_unlocked or inp.start[cid] + inp.wsp_limit <= lvl or lvl + 1 > hc.WSP_MAX:
            return None
        if hidden(inp, L):
            return None
        c = hc.wsp_cost_adj(name, lvl + 1, inp)
        if c is None or c <= 0:
            return None
        return 1, Cost(coins=c)
    return step


def _mod_step(cid: str):
    def step(p: PlayerState, L: dict):
        inp = _ctx(p, L)
        lvl = L[cid]
        limit = 300 if inp.armor.level > 159 else 0        # eHP!CW34 (from eHP!AR4)
        if lvl < 160 or lvl >= 300 or inp.start[cid] + limit <= lvl:
            return None
        c = hc.module_coin_cost(lvl)
        if c is None:
            return None
        return 1, Cost(coins=c * (1 - inp.module_coin_cost_lab * 0.01))
    return step


def _hl(inp: HpInputs, lab: str, cid: str) -> bool:
    return inp.hidden_locked(lab, inp.start[cid])


def _def98(inp: HpInputs, L: dict) -> bool:
    return abs(_def_pct(inp, L) - 0.98) < 1e-12


def _time_gain(p: PlayerState, L: dict, new: dict, base: float, val: float) -> float:
    """ROI numerators of eHP!EE:FC: most are eHP(new)/eHP-1, a few are
    ratios of a single multiplier (as in the sheet)."""
    inp = L[CTX]
    cid = _changed(L, new)
    l = L.get(cid, 0)
    if cid == H:
        return (1 + 0.03 * (l + 1)) / (1 + 0.03 * l) - 1
    if cid == DWH:
        return (5 + 0.25 * (l + 1)) / (5 + 0.25 * l) - 1
    if cid == HM:
        return (1 + 0.2 * (2 + l)) / (1 + 0.2 * (1 + l)) - 1
    if cid in (AMBA, PMBA):
        prim, ass = _armor_stats(inp, L)
        st = inp.armor.assist_bonus_stone
        now = hc.epg_module_bonus(prim, L[PMBA], True, ass, st, L[AMBA])
        nxt = hc.epg_module_bonus(prim, new[PMBA], True, ass, st, new[AMBA])
        return nxt / now - 1
    if cid == DE:
        return _disco(inp, l + 1) / _disco(inp, l) - 1
    if cid == MOD:
        r = inp.armor.rarity
        return hc.modstat("armor", r, l + 1) / hc.modstat("armor", r, l) - 1
    if cid == MODA:
        a = inp.armor
        f = lambda lv: hc.eph_armor(1, True, hc.modstat("armor", a.assist_rarity, lv), a.assist_bonus_stone, L[AMBA])
        return f(l + 1) / f(l) - 1
    return val / base - 1


def _time_metric(p: PlayerState, c: Cost) -> float:
    return hc.time_metric(p, c.coins, c.seconds)


def _mx(name: str):
    return lambda p: hc.LAB_MAX[name]


def _time_model() -> PathModel:
    no = lambda inp: False
    cands = [
        Candidate(H, "Health", "lab", "Здоровье башни +3% за уровень", _time_lab_step(H, no), _mx("Health")),
        Candidate(DA, "Defense Absolute", "lab", "Абсолютная защита +3% за уровень",
                  _time_lab_step(DA, no), _mx("Defense Absolute")),
        Candidate(DP, "Defense %", "lab", "Защита +0.2% за уровень (снижение урона)",
                  _time_lab_step(DP, lambda i: _hl(i, "Defense %", DP) or _def98(i, i.start),
                                 extra=_def98), _mx("Defense %")),
        Candidate(WH, "Wall Health", "lab", "Здоровье стены +2% от HP башни",
                  _time_lab_step(WH, lambda i: not i.wall or _hl(i, "Wall Health", WH)), _mx("Wall Health")),
        Candidate(WF, "Wall Fortification", "lab", "Укрепление стены +20% к её здоровью",
                  _time_lab_step(WF, lambda i: not i.wall or _hl(i, "Wall Fortification", WF)),
                  _mx("Wall Fortification")),
        Candidate(RPM, "Recovery Package Max", "lab", "Максимум пакетов восстановления +1%",
                  _time_lab_step(RPM, lambda i: not i.recovery or _hl(i, "Recovery Package Max", RPM)),
                  _mx("Recovery Package Max")),
        # NB: the sheet hides Standard Perks Bonus with the flag of Improve
        # Trade-off Perks (eHP!DR5 refers to DS$2) - kept as is.
        Candidate(SPB, "Standard Perks Bonus", "lab", "Усиление стандартных перков (HP, защита) +1%",
                  _time_lab_step(SPB, lambda i: not i.perk_on("ito_dmg") or _hl(i, "Improve Trade-off Perks", ITO)),
                  _mx("Standard Perks Bonus")),
        Candidate(ITO, "Improve Trade-off Perks", "lab", "Перк «−50% урона врагов» сильнее на 1%",
                  _time_lab_step(ITO, lambda i: not i.perk_on("ito_dmg") or _hl(i, "Improve Trade-off Perks", ITO)),
                  _mx("Improve Trade-off Perks")),
        Candidate(CF, "Chrono Field Reduction %", "lab", "Хронополе снижает урон врагов (+0.5%)",
                  _time_lab_step(CF, lambda i: not i.chrono or _hl(i, "Chrono Field Reduction %", CF)),
                  _mx("Chrono Field Reduction %")),
        Candidate(DWH, "Death Wave Health", "lab", "Волна смерти даёт +25% HP башни",
                  _time_lab_step(DWH, lambda i: not i.dw_owned or _hl(i, "Death Wave Health", DWH)),
                  _mx("Death Wave Health")),
        Candidate(CT, "Chain Thunder", "lab", "Цепная молния снижает урон врагов (+3%)",
                  _time_lab_step(CT, lambda i: not i.chain_thunder or _hl(i, "Chain Thunder", CT),
                                 extra=lambda i, L: i.cl_share / 6 * 10 <= 0.03 * L[CT]), _mx("Chain Thunder")),
        Candidate(HM, "Health Mastery", "card_mastery", "Мастерство карты Health: +20% к её множителю",
                  _time_lab_step(HM, lambda i: not i.mastery_on("Health") or _hl(i, "Health Mastery", HM),
                                 cost_name="Card Mastery"), _mx("Health Mastery")),
        Candidate(EDM, "Extra Defense Mastery", "card_mastery", "Мастерство карты Extra Defense: +0.7% защиты",
                  _time_lab_step(EDM, lambda i: not i.mastery_on("Extra Defense")
                                 or _hl(i, "Extra Defense Mastery", EDM),
                                 cost_name="Card Mastery", extra=_def98), _mx("Extra Defense Mastery")),
        Candidate(AMSA, "Assist Module Substats - Armor", "lab", "Сабстаты ассист-брони сильнее (защита, стена)",
                  _time_lab_step(AMSA, lambda i: not i.armor.has_assist
                                 or _hl(i, "Assist Module Substats - Armor", AMSA)),
                  _mx("Assist Module Substats - Armor")),
        Candidate(AMSG, "Assist Module Substats - Generator", "lab", "Сабстаты ассист-генератора (макс. пакетов)",
                  _time_lab_step(AMSG, lambda i: not (i.recovery and i.gen.has_assist)
                                 or _hl(i, "Assist Module Substats - Generator", AMSG)),
                  _mx("Assist Module Substats - Generator")),
        Candidate(AMSC, "Assist Module Substats - Core", "lab", "Сабстаты ассист-ядра для Купола (The Dome)",
                  _time_lab_step(AMSC, lambda i: not (i.dome_owned and i.core_has_assist)
                                 or _hl(i, "Assist Module Substats - Core", AMSC)),
                  _mx("Assist Module Substats - Core")),
        Candidate(AMBA, "Assist Module Bonus - Armor", "lab", "Бонус ассист-брони к HP башни",
                  _time_lab_step(AMBA, lambda i: not i.armor.has_assist
                                 or _hl(i, "Assist Module Bonus - Armor", AMBA)),
                  _mx("Assist Module Bonus - Armor")),
        Candidate(PMBA, "Primary Module Bonus - Armor", "lab", "Основной бонус брони к HP +1%",
                  _time_lab_step(PMBA, lambda i: i.lab_blocked("Primary Module Bonus - Armor", i.start[PMBA] + 1)
                                 or _hl(i, "Primary Module Bonus - Armor", PMBA)),
                  _mx("Primary Module Bonus - Armor")),
        Candidate(DE, "Dissonant Echo - Defense", "lab", "Диссонанс (защита): HP от рекордов других тиров",
                  _time_lab_step(DE, lambda i: i.lab_blocked("Dissonant Echo - Defense", i.start[DE] + 1)
                                 or _hl(i, "Dissonant Echo - Defense", DE)),
                  _mx("Dissonant Echo - Defense")),
        Candidate(WSP_H, "Health +", "wsplus", "Улучшение мастерской Health+: +1% HP",
                  _wsp_step(WSP_H, "Health", lambda i, L: False), lambda p: hc.WSP_MAX),
        Candidate(WSP_DA, "Defense Absolute +", "wsplus", "Defense Absolute+: +1% абс. защиты (после 500B на WS+)",
                  _wsp_step(WSP_DA, "Defense Absolute", lambda i, L: _wsp_spent(i, L) < 5e11), lambda p: hc.WSP_MAX),
        Candidate(WSP_W, "Wall Health +", "wsplus", "Wall Health+: +1% здоровья стены (после 50T на WS+)",
                  _wsp_step(WSP_W, "Wall Health", lambda i, L: not i.wall or _wsp_spent(i, L) < 5e13),
                  lambda p: hc.WSP_MAX),
        Candidate(WSP_RP, "Recovery Package +", "wsplus", "Recovery Package+: +1% к пакетам (после 50T на WS+)",
                  _wsp_step(WSP_RP, "Recovery Package", lambda i, L: not i.recovery or _wsp_spent(i, L) < 5e13),
                  lambda p: hc.WSP_MAX),
        Candidate(MOD, "Primary Module - Armor", "module", "Уровень основной брони (бонус HP), монеты",
                  _mod_step(MOD), lambda p: 300),
        Candidate(MODA, "Assist Module - Armor", "module", "Уровень ассист-брони (бонус HP), монеты",
                  _mod_step(MODA), lambda p: 300),
    ]
    return PathModel(
        id="hp.time", tab="hp", title="Время и монеты", unit="days",
        level_cap=300,  # eHP!BE12/BE13 default "All" -> EPG_MODULE_LEVEL_LIMIT = 300
        description="Эффективное здоровье (eHP): прирост за день лабораторий/фарма монет "
                    "(лист eHP, путь Time & Coin).",
        candidates=cands, initial_levels=_time_initial,
        objective=lambda p, L: _ehp(_ctx(p, L), L), objective_label="eHP",
        metric=_time_metric, gain=_time_gain,
    )


# ============================================================ eHP Stone

def _stone_initial(p: PlayerState) -> dict:
    inp = HpInputs.from_player(p)
    L = {CTX: inp,
         S_AMSA: inp.armor.assist_substat_stone, S_AMSG: inp.gen.assist_substat_stone,
         S_AMSC: inp.core.assist_substat_stone, S_AMBA: inp.armor.assist_bonus_stone,
         U_HM: 1 if inp.mastery_on("Health") else 0,
         U_EDM: 1 if inp.mastery_on("Extra Defense") else 0,
         D_BLOCK: inp.dome_levels[0], D_AMP: inp.dome_levels[1], D_CD: inp.dome_levels[2],
         D_PRES: inp.dome_pres}
    inp.start = {k: v for k, v in L.items() if k != CTX}
    return L


def _stone_dome(inp: HpInputs, L: dict) -> float:
    """eHP Stone!CQ."""
    if not inp.dome_owned:
        return 1.0
    f = hc.epg_assist_sub_cap(inp.core_has_assist, L[S_AMSC], inp.lab("Assist Module Substats - Core"))
    return hc.dome_multiplier(inp, L[D_BLOCK], L[D_AMP], L[D_CD], max(L[D_PRES], 0), f)


def _stone_ehp(inp: HpInputs, L: dict) -> float:
    """eHP Stone!CS."""
    a, g, lab = inp.armor, inp.gen, inp.lab
    # CG: WS Health capped at 6000 + IT tier (CB, always 0) + assist IT if a primary IT exists
    ws_h = hc.ws_value("Health", min(inp.ws["Health_level"], 6000 + (inp.it_ass if inp.it_prim > 0 else 0)))
    health = hc.eph_health(ws_h, lab("Health"), inp.has_card("Health"), inp.card["Health"][1],
                           L[U_HM] >= 1, lab("Health Mastery") if inp.mastery_on("Health") else inp.compare_mastery,
                           inp.wsp["Health"], inp.perk_on("max_health"), lab("Standard Perks Bonus"),
                           inp.perk_on("cto"), inp.perk_on("rto"), inp.relic["Health"],
                           inp.vault["Health"] * 0.05, inp.dw_owned, lab("Death Wave Health"),
                           _disco(inp, lab("Dissonant Echo - Defense")))
    prim = hc.modstat("armor", a.rarity, a.level)
    ass = hc.modstat("armor", a.assist_rarity, a.assist_level) if a.has_assist else 1.0
    mod = hc.epg_module_bonus(prim, lab("Primary Module Bonus - Armor"), a.has_assist, ass, L[S_AMBA],
                              lab("Assist Module Bonus - Armor"))
    spb = lab("Standard Perks Bonus")
    dabs = hc.eph_dabs(inp.ws["Defense Absolute"], lab("Defense Absolute"), inp.has_card("Fortress"),
                       inp.card["Fortress"][1], L[S_AMSA], lab("Assist Module Substats - Armor"),
                       a.subs.get("Defense Absolute", 0.0), a.assist_subs.get("Defense Absolute", 0.0),
                       inp.wsp["Defense Absolute"], inp.perk_on("dabs"), spb, inp.relic["Defense Absolute"],
                       inp.vault["Defense Absolute"] * 0.05) * inp.enemies
    defp = 1 / (1 - hc.eph_def_pct(
        inp.ws["Defense %"], lab("Defense %"), inp.has_card("Extra Defense"), inp.card["Extra Defense"][1],
        L[U_EDM] >= 1, lab("Extra Defense Mastery") if inp.mastery_on("Extra Defense") else inp.compare_mastery,
        L[S_AMSA], lab("Assist Module Substats - Armor"), a.subs.get("Defense %", 0.0),
        a.assist_subs.get("Defense %", 0.0), inp.perk_on("def_pct"), spb, inp.relic["Defense %"],
        inp.vault["Defense %"] * 0.005))
    wall = hc.eph_wall_health(inp.ws["Wall Health"], lab("Wall Health"), L[S_AMSA],
                              lab("Assist Module Substats - Armor"), a.subs.get("Wall Health", 0.0),
                              a.assist_subs.get("Wall Health", 0.0), inp.wsp["Wall Health"],
                              inp.sf_prim, inp.sf_ass, lab("Wall Fortification")) if inp.wall else 0.0
    pkg = hc.eph_max_rcvr(inp.ws["Max Recovery"], lab("Recovery Package Max"), L[S_AMSG],
                          lab("Assist Module Substats - Generator"), g.subs.get("Max Recovery", 0.0),
                          g.assist_subs.get("Max Recovery", 0.0), inp.wsp["Recovery Package"],
                          inp.vault["Max Recovery"] * 0.2) if inp.recovery else 0.0
    to = 1 / (1 - (0.5 * (1 + 0.01 * lab("Improve Trade-off Perks")) if inp.perk_on("ito_dmg") else 0))
    cf = 1 / (1 - (0.10 + 0.005 * lab("Chrono Field Reduction %") if inp.chrono else 0))
    ct = 1 / (1 - (min(inp.cl_share / 6 * 10, 0.03 * lab("Chain Thunder")) if inp.chain_thunder else 0))
    return hc.eph_ehp(health, mod, dabs, wall, pkg, to, defp * cf * ct * _stone_dome(inp, L))


def _stone_assist_step(cid: str, cap: int, hidden):
    def step(p, L):
        inp = _ctx(p, L)
        lvl = L[cid]
        if lvl >= cap or hidden(inp):
            return None
        return 1, Cost(stones=12 + (lvl + 1) * 3)
    return step


def _unlock_step(cid: str, cost: float, hidden):
    def step(p, L):
        inp = _ctx(p, L)
        if L[cid] >= 1 or hidden(inp):
            return None
        return 1, Cost(stones=cost)
    return step


_DOME_STAT = {D_BLOCK: ("Block", 35), D_AMP: ("Amplification", 19), D_CD: ("Cooldown", 25)}


def _dome_step(cid: str):
    stat, cap = _DOME_STAT[cid]

    def step(p, L):
        inp = _ctx(p, L)
        lvl = L[cid]
        if not inp.dome_owned or lvl >= cap or (cid == D_CD and inp.dome_hit_interval <= 0):
            return None
        c = hc.uw_cost("The Dome", stat, lvl + 1)
        return (1, Cost(stones=c)) if c else None
    return step


def _pres_cost(inp: HpInputs, lvl: int):
    if lvl < 0:
        return hc.next_uwp_cost(inp.unlocked_uwp, 0)
    return hc.uw_cost("The Dome", "Preservation", lvl + 1)


def _pres_step(p, L):
    inp = _ctx(p, L)
    lvl = L[D_PRES]
    if not inp.dome_owned or lvl >= 10:
        return None
    c = _pres_cost(inp, lvl)
    return (1, Cost(stones=c)) if c else None


def _pres_best_roi(inp: HpInputs, L: dict):
    """eHP Stone!DJ: EPP_BEST_ROI_OVER_NEXT_LEVELS with the UW+ lookahead
    (when Dome+ is locked, unlocking is judged together with the next
    hp_uwp_lookahead Preservation levels)."""
    cf = L[D_PRES]
    cur = cf + 2
    look = max(1, inp.uwp_lookahead) + 1 if cf == -1 else cur + 1
    cost_to = []
    acc = 0.0
    for step in range(look):
        if step >= 1:
            add = (hc.next_uwp_cost(inp.unlocked_uwp, 0) if cf == -1 else 0) if step == 1 \
                else hc.uw_cost("The Dome", "Preservation", step - 1)
            if add is None:
                break
            acc += add
        cost_to.append(acc)
    last = min(look, len(cost_to))
    if cur >= last:
        return None
    base = _stone_dome(inp, L)
    best = -math.inf
    for t in range(cur + 1, last + 1):
        Lt = dict(L)
        Lt[D_PRES] = t - 2
        try:
            g = _stone_dome(inp, Lt) / base - 1
            best = max(best, g / (cost_to[t - 1] - cost_to[cur - 1]))
        except ZeroDivisionError:
            continue
    return best if best > 0 else None


def _stone_gain(p, L, new, base, val):
    inp = L[CTX]
    cid = _changed(L, new)
    if cid == S_AMBA:
        a = inp.armor
        prim = hc.modstat("armor", a.rarity, a.level)
        ass = hc.modstat("armor", a.assist_rarity, a.assist_level) if a.has_assist else 1.0
        f = lambda st: hc.epg_module_bonus(prim, inp.lab("Primary Module Bonus - Armor"), True, ass, st,
                                           inp.lab("Assist Module Bonus - Armor"))
        return f(new[cid]) / f(L[cid]) - 1
    if cid == D_PRES:
        roi = _pres_best_roi(inp, L)
        if roi is None:
            return NAN
        return roi * _pres_cost(inp, L[D_PRES])       # the engine divides by this cost
    g = val / base - 1
    if cid in (U_HM, U_EDM, D_BLOCK, D_AMP, D_CD) and not g > 0:
        return NAN                                    # IF(Gain > 0, Gain, "")
    return g


def _stone_model() -> PathModel:
    locked = lambda name: (lambda i: i.hide_locked and not i.unlocked(name))
    ams_armor_subs = ("Defense %", "Defense Absolute", "Wall Health")
    cands = [
        Candidate(S_AMSA, "Assist Module Substats - Armor", "module_stone",
                  "Камни: кап сабстатов ассист-брони (защита, абс. защита, стена)",
                  _stone_assist_step(S_AMSA, 69, lambda i: not i.armor.has_assist
                                     or sum(i.armor.assist_subs.get(n, 0.0) for n in ams_armor_subs) == 0
                                     or locked("Assist Module Substats - Armor")(i)),
                  lambda p: 69),
        Candidate(S_AMSG, "Assist Module Substats - Generator", "module_stone",
                  "Камни: кап сабстатов ассист-генератора (макс. пакетов)",
                  _stone_assist_step(S_AMSG, 69, lambda i: not i.recovery
                                     or i.gen.assist_subs.get("Max Recovery", 0.0) == 0
                                     or not i.gen.has_assist or locked("Assist Module Substats - Generator")(i)),
                  lambda p: 69),
        Candidate(S_AMSC, "Assist Module Substats - Core", "module_stone",
                  "Камни: кап сабстатов ассист-ядра (Купол)",
                  _stone_assist_step(S_AMSC, 69, lambda i: not (i.dome_owned and i.core_has_assist)
                                     or locked("Assist Module Substats - Core")(i)),
                  lambda p: 69),
        Candidate(S_AMBA, "Assist Module Bonus - Armor", "module_stone",
                  "Камни: кап бонуса ассист-брони к HP",
                  _stone_assist_step(S_AMBA, 99, lambda i: not i.armor.has_assist
                                     or locked("Assist Module Bonus - Armor")(i)),
                  lambda p: 99),
        Candidate(U_HM, "Health Mastery", "card_mastery", "Открыть мастерство карты Health (750 камней)",
                  _unlock_step(U_HM, 750, lambda i: i.mastery_on("Health") or not i.has_card("Health")),
                  lambda p: 1),
        Candidate(U_EDM, "Extra Defense Mastery", "card_mastery",
                  "Открыть мастерство карты Extra Defense (1000 камней)",
                  _unlock_step(U_EDM, 1000, lambda i: i.mastery_on("Extra Defense")
                               or not i.has_card("Extra Defense")),
                  lambda p: 1),
        # Infinity Threshold (eHP Stone!DF) is hidden by a constant TRUE in the sheet - omitted.
        Candidate(D_BLOCK, "Dome Block", "uw", "Купол: блок урона", _dome_step(D_BLOCK), lambda p: 35),
        Candidate(D_AMP, "Dome Amplification", "uw", "Купол: усиление блока за стак", _dome_step(D_AMP),
                  lambda p: 19),
        Candidate(D_CD, "Dome Cooldown", "uw", "Купол: перезарядка стаков", _dome_step(D_CD), lambda p: 25),
        Candidate(D_PRES, "Dome Preservation", "uw_plus",
                  "Купол+: сохранённые стаки (открытие UW+ с просмотром вперёд)", _pres_step, lambda p: 10),
    ]
    return PathModel(
        id="hp.stones", tab="hp", title="Камни", unit="stones",
        level_cap=None,  # eHP Stone: no "+N levels" limit input
        description="Эффективное здоровье (eHP): прирост на камень — модули, мастерства, The Dome "
                    "(лист eHP Stone).",
        candidates=cands, initial_levels=_stone_initial,
        objective=lambda p, L: _stone_ehp(_ctx(p, L), L), objective_label="eHP",
        gain=_stone_gain,
    )


# ============================================================= eHP Keys

_VAULT = {V_H: "Health", V_DA: "Defense Absolute", V_DP: "Defense %", V_MR: "Max Recovery"}


def _keys_initial(p: PlayerState) -> dict:
    inp = HpInputs.from_player(p)
    L = {CTX: inp}
    for cid, name in _VAULT.items():
        L[cid] = inp.vault[name]
    inp.start = {k: v for k, v in L.items() if k != CTX}
    return L


def _keys_defp(inp: HpInputs, L: dict) -> float:
    a, lab = inp.armor, inp.lab
    return 1 / (1 - hc.eph_def_pct(
        inp.ws["Defense %"], lab("Defense %"), inp.has_card("Extra Defense"), inp.card["Extra Defense"][1],
        inp.mastery_on("Extra Defense"), lab("Extra Defense Mastery"), a.assist_substat_stone,
        lab("Assist Module Substats - Armor"), a.subs.get("Defense %", 0.0), a.assist_subs.get("Defense %", 0.0),
        inp.perk_on("def_pct"), lab("Standard Perks Bonus"), inp.relic["Defense %"], L[V_DP] * 0.005))


def _keys_ehp(inp: HpInputs, L: dict) -> float:
    """eHP Keys!CV (vault levels BV:BY, everything else at current levels)."""
    a, g, lab = inp.armor, inp.gen, inp.lab
    spb = lab("Standard Perks Bonus")
    health = hc.eph_health(inp.ws["Health"], lab("Health"), inp.has_card("Health"), inp.card["Health"][1],
                           inp.mastery_on("Health"), lab("Health Mastery"), inp.wsp["Health"],
                           inp.perk_on("max_health"), spb, inp.perk_on("cto"), inp.perk_on("rto"),
                           inp.relic["Health"], L[V_H] * 0.05, inp.dw_owned, lab("Death Wave Health"),
                           _disco(inp, lab("Dissonant Echo - Defense")))
    mod = hc.epg_module_bonus(hc.modstat("armor", a.rarity, a.level), lab("Primary Module Bonus - Armor"),
                              a.has_assist, hc.modstat("armor", a.assist_rarity, a.assist_level),
                              a.assist_bonus_stone, lab("Assist Module Bonus - Armor"))
    dabs = hc.eph_dabs(inp.ws["Defense Absolute"], lab("Defense Absolute"), inp.has_card("Fortress"),
                       inp.card["Fortress"][1], a.assist_substat_stone, lab("Assist Module Substats - Armor"),
                       a.subs.get("Defense Absolute", 0.0), a.assist_subs.get("Defense Absolute", 0.0),
                       inp.wsp["Defense Absolute"], inp.perk_on("dabs"), spb, inp.relic["Defense Absolute"],
                       L[V_DA] * 0.05) * inp.enemies
    wall = hc.eph_wall_health(inp.ws["Wall Health"], lab("Wall Health"), a.assist_substat_stone,
                              lab("Assist Module Substats - Armor"), a.subs.get("Wall Health", 0.0),
                              a.assist_subs.get("Wall Health", 0.0), inp.wsp["Wall Health"], inp.sf_prim,
                              inp.sf_ass, lab("Wall Fortification")) if inp.wall else 0.0
    pkg = hc.eph_max_rcvr(inp.ws["Max Recovery"], lab("Recovery Package Max"), g.assist_substat_stone,
                          lab("Assist Module Substats - Generator"), g.subs.get("Max Recovery", 0.0),
                          g.assist_subs.get("Max Recovery", 0.0), inp.wsp["Recovery Package"],
                          L[V_MR] * 0.2) if inp.recovery else 0.0
    to = 1 / (1 - (0.5 * (1 + 0.01 * lab("Improve Trade-off Perks")) if inp.perk_on("ito_dmg") else 0))
    cf = 1 / (1 - (0.10 + 0.005 * lab("Chrono Field Reduction %") if inp.chrono else 0))
    ct = 1 / (1 - (min(inp.cl_share / 6 * 10, 0.03 * lab("Chain Thunder")) if inp.chain_thunder else 0))
    dome = 1.0
    if inp.dome_owned:
        f = hc.epg_assist_sub_cap(inp.core_has_assist, inp.core.assist_substat_stone,
                                  lab("Assist Module Substats - Core"))
        dome = hc.dome_multiplier(inp, *inp.dome_levels, max(inp.dome_pres, 0), f)
    return hc.eph_ehp(health, mod, dabs, wall, pkg, to, _keys_defp(inp, L) * cf * ct * dome)


def _vault_step(cid: str):
    name = _VAULT[cid]

    def step(p, L):
        inp = _ctx(p, L)
        lvl = L[cid]
        if lvl >= hc.vault_max_level(name):
            return None
        if cid == V_DP and _keys_defp(inp, L) >= 50:
            return None
        if cid == V_MR and not inp.recovery:
            return None
        c = hc.vault_cost(name, lvl + 1)
        return (1, Cost(keys=c)) if c else None
    return step


def _keys_model() -> PathModel:
    cands = [
        Candidate(V_H, "Health", "vault", "Хранилище: +5% HP башни", _vault_step(V_H),
                  lambda p: hc.vault_max_level("Health")),
        Candidate(V_DA, "Defense Absolute", "vault", "Хранилище: +5% абсолютной защиты", _vault_step(V_DA),
                  lambda p: hc.vault_max_level("Defense Absolute")),
        Candidate(V_DP, "Defense %", "vault", "Хранилище: +0.5% защиты", _vault_step(V_DP),
                  lambda p: hc.vault_max_level("Defense %")),
        Candidate(V_MR, "Max Recovery", "vault", "Хранилище: +20% к максимуму пакетов", _vault_step(V_MR),
                  lambda p: hc.vault_max_level("Max Recovery")),
    ]
    return PathModel(
        id="hp.keys", tab="hp", title="Ключи", unit="keys",
        level_cap=None,  # eHP Keys: no labs/WS+ limit (CK32 = armor module rule, in-path)
        description="Эффективное здоровье (eHP): прирост на ключ — улучшения Хранилища (лист eHP Keys).",
        candidates=cands, initial_levels=_keys_initial,
        objective=lambda p, L: _keys_ehp(_ctx(p, L), L), objective_label="eHP",
    )


# ================================================================ eRegen

_REGEN_LABS = (HR, WR, SPB, ITO, HRM, SWM, AMSA)
_WALL_REGEN_FLOOR = 1e-12


def _regen_initial(p: PlayerState) -> dict:
    inp = HpInputs.from_player(p)
    L = {CTX: inp}
    for cid in _REGEN_LABS:
        L[cid] = inp.lab(_lab(cid))
    L[WSP_HR] = inp.wsp["Health Regen"]
    inp.start = {k: v for k, v in L.items() if k != CTX}
    return L


def _health_regen(inp: HpInputs, L: dict) -> float:
    """eRegen!CG."""
    a = inp.armor
    return hc.eph_regen(inp.ws["Health Regen"], L[HR], inp.has_card("Health Regen"), inp.card["Health Regen"][1],
                        inp.mastery_on("Health Regen"), L[HRM], a.assist_substat_stone, L[AMSA],
                        a.subs.get("Health Regen", 0.0), a.assist_subs.get("Health Regen", 0.0), L[WSP_HR],
                        inp.perk_on("regen"), L[SPB], inp.perk_on("ito_hp"), inp.perk_on("rto"), L[ITO],
                        inp.relic["Health Regen"], inp.vault["Health Regen"] * 0.05,
                        inp.mastery_on("Second Wind"), L[SWM])


def _regen_value(inp: HpInputs, L: dict) -> float:
    """eRegen!CI = CG*CH. CH = 0 (no Wall Regen lab) is floored at a tiny value
    so the first Wall Regen level gets a finite, dominant ROI (the sheet gives
    #DIV/0! there)."""
    ch = hc.eph_wall_regen(L[WR], inp.sf_prim, inp.sf_ass)
    return _health_regen(inp, L) * max(ch, _WALL_REGEN_FLOOR)


def _regen_lab_step(cid: str, hidden, cost_name: str | None = None):
    lab = _lab(cid)

    def step(p, L):
        inp = _ctx(p, L)
        lvl = L[cid]
        if inp.start[cid] + inp.lab_limit <= lvl:
            return None
        if inp.ws["Health Regen"] == 0 or not inp.regen_wall or hidden(inp):
            return None
        if inp.lab_blocked(lab, lvl + 1):
            return None
        st = hc.lab_step(inp, lab, lvl, cost_name)
        return (1, Cost(coins=st[0], seconds=st[1])) if st else None
    return step


def _regen_wsp_step(p, L):
    inp = _ctx(p, L)
    lvl = L[WSP_HR]
    if not inp.we_unlocked or inp.start[WSP_HR] + inp.wsp_limit <= lvl or lvl + 1 > hc.WSP_MAX:
        return None
    if inp.ws["Health Regen"] == 0 or not inp.regen_wall:
        return None
    c = hc.wsp_cost_adj("Health Regen", lvl + 1, inp)
    return (1, Cost(coins=c)) if c else None


def _regen_model() -> PathModel:
    locked = lambda name: (lambda i: i.hide_locked and not i.unlocked(name))
    cands = [
        Candidate(HR, "Health Regen", "lab", "Регенерация HP +3% (реген стены от неё)",
                  _regen_lab_step(HR, lambda i: False), _mx("Health Regen")),
        Candidate(WR, "Wall Regen", "lab", "Реген стены: +10% от регена башни",
                  _regen_lab_step(WR, locked("Wall Regen")), _mx("Wall Regen")),
        Candidate(SPB, "Standard Perks Bonus", "lab", "Перк регена сильнее на 1%",
                  _regen_lab_step(SPB, lambda i: not i.perk_on("regen") or locked("Standard Perks Bonus")(i)),
                  _mx("Standard Perks Bonus")),
        Candidate(ITO, "Improve Trade-off Perks", "lab", "Перк «реген x8 / −60% HP» сильнее на 1%",
                  _regen_lab_step(ITO, lambda i: not i.perk_on("rto") or locked("Improve Trade-off Perks")(i)),
                  _mx("Improve Trade-off Perks")),
        Candidate(HRM, "Health Regen Mastery", "card_mastery", "Мастерство карты Health Regen: +40% к её множителю",
                  _regen_lab_step(HRM, lambda i: not i.mastery_on("Health Regen") or locked("Health Regen Mastery")(i),
                                  cost_name="Card Mastery"), _mx("Health Regen Mastery")),
        Candidate(SWM, "Second Wind Mastery", "card_mastery", "Мастерство Second Wind: +90% регена",
                  _regen_lab_step(SWM, lambda i: not i.mastery_on("Second Wind") or locked("Second Wind Mastery")(i),
                                  cost_name="Card Mastery"), _mx("Second Wind Mastery")),
        Candidate(AMSA, "Assist Module Substats - Armor", "lab", "Сабстат регена у ассист-брони сильнее",
                  _regen_lab_step(AMSA, lambda i: not i.armor.has_assist
                                  or locked("Assist Module Substats - Armor")(i)),
                  _mx("Assist Module Substats - Armor")),
        Candidate(WSP_HR, "Health Regen +", "wsplus", "Улучшение мастерской Health Regen+: +1% регена",
                  _regen_wsp_step, lambda p: hc.WSP_MAX),
    ]
    return PathModel(
        id="hp.regen", tab="hp", title="Реген", unit="days",
        level_cap=300,  # eRegen!CF7/CF8 = eHP!BE12/BE13 "All" -> 300
        description="Реген стены (Wall eRegen = реген HP × Wall Regen): прирост за день "
                    "(лист eRegen). Работает, только если включено «Реген: учитывать стену» (eRegen!AR21).",
        candidates=cands, initial_levels=_regen_initial,
        objective=lambda p, L: _regen_value(_ctx(p, L), L), objective_label="Wall eRegen",
        metric=_time_metric,
    )


def models() -> list[PathModel]:
    return [_time_model(), _stone_model(), _keys_model(), _regen_model()]
