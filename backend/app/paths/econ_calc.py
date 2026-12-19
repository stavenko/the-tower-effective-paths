"""eEcon objective ("Avg. CPK", eEcon!CS..DV) shared by the econ paths.

`EconInputs.from_player(p)` reads everything the eEcon sheets take from _IDS
and the USER INPUTS block. `econ_state(inp, L)` computes every factor of one
row of the "eEcon Calculation" block for the variable levels `L` (a dict with
the keys of `EconInputs.base_levels()`; missing keys fall back to the player).

PlayerState fields read here (in addition to the conventions of app/player.py):
- labs / lab_targets: lab names as in the sheet (case-insensitive).
- workshop: "Coin / Kill Bonus", "Free Attack Upgrade", "Free Defense Upgrade",
  "Free Utility Upgrade", "Package Chance" (coin or cash level, the max is used).
- workshop_plus: DVT_Workshop "Workshop +" names ("Coin Bonus", "Free Upgrades", ...);
  "Coin Bonus +" style keys are accepted too.
- uws: {"Golden Tower": {"unlocked": 1, "Multiplier": l, "Duration": l, "Cooldown": l}},
  "Black Hole": Duration/Cooldown, "Death Wave": Quantity/Cooldown,
  "Spotlight": Angle/Quantity. Optional "targets": {stat: level} (UW target levels).
- uw_plus: {"Golden Tower": {"unlocked": 1, "Golden Combo": l}} (GT+ locked = -1).
- cards: {"Coins": {"level": 1..7, "active": bool, "mastery_unlocked": bool}} for
  Coins, Extra Orb, Free Upgrades, Wave Skip, Intro Sprint, Recovery Package,
  Wave Accelerator. Mastery levels are the labs "<Card> Mastery". If
  "mastery_unlocked" is absent, mastery > 0 means unlocked.
- modules["generator"|"core"]: name (unique effect), rarity, level, substats,
  assist; stone upgrades of the assist slot (Modules sheet, "Assist level"):
  modules["generator"]["assist_bonus_level"], ["assist_substat_level"],
  modules["core"]["assist_substat_level"] (0..99 / 0..69).
- relics: "Coins", "Free Attack Upgrade", ..., "Lab Speed"; themes/relics "TS Coin Bonus"
  (total multiplier, default 1).
- vault: "Coins / Kill", "Free Attack Upgrade", "Free Defense Upgrade",
  "Free Utility Upgrade", "Golden Tower Bonus", "Enhancements Discount".
- bots: {"Golden Bot": {"unlocked": 1, "Bonus": l, "Duration": l, "Cooldown": l}}.
- perks: {"enabled": True, "active": ["All Coin Bonus", "Free Upgrade Chance for all",
  "Coins / - Health", "Golden Tower Bonus", "Black Hole Duration",
  "Wave on Death Wave (Effect Wave)"]} (perk names as in the game / _IDS).
- player: "tier" (int), "farming_tier" (int, default tier), "coin_multiplier"
  ("x1.5" or number), "tier_pbs" {tier: wave} (lab unlock check),
  "dissonant_pbs" {"Utility": {tier: wave}}, "uws_unlocked" (count, default
  number of owned UWs), "uwp_unlocked" (count of UW+ owned).
"""
from __future__ import annotations

import math
import operator
from dataclasses import dataclass, field
from functools import lru_cache
from typing import Any

from ..player import PlayerState
from . import econ_data as D

TIER_MULT = [1, 1.8, 2.6, 3.4, 4.2, 5, 5.8, 6.6, 7.5, 8.7, 10.3, 12.2, 14.7, 17.6,
             21.3, 25.2, 29.1, 33, 40, 48, 60, 72, 86, 103]

# lab rows of eEcon!BE5:BH35 used by the paths: name -> max level (BH)
LAB_MAX = {
    "Coins / Kill Bonus": 99, "Recovery Package Chance": 20, "Package After Boss": 1,
    "Workshop Utility Discount": 99, "Labs Coin Discount": 99,
    "Enhancement Attack - Coin Discount": 100, "Enhancement Defense - Coin Discount": 100,
    "Enhancement Utility - Coin Discount": 100, "Dissonant Echo - Utility": 20,
    "Golden Tower Bonus": 25, "Golden Tower Duration": 20, "Death Wave Coin Bonus": 20,
    "Black Hole Coin Bonus": 20, "Spotlight Coin Bonus": 20, "Coins Mastery": 9,
    "Extra Orb Mastery": 9, "Wave Skip Mastery": 9, "Intro Sprint Mastery": 9,
    "Wave Accelerator Mastery": 9, "Standard Perks Bonus": 25, "Improve Trade-off Perks": 10,
    "Gold Bot - Cooldown": 25, "Gold Bot - Duration": 20,
    "Assist Module Substats - Generator": 30, "Assist Module Substats - Core": 30,
    "Assist Module Bonus - Generator": 30, "Module Coin Cost": 30,
    "Primary Module Bonus - Generator": 30,
}

# defaults of the USER INPUTS block (settings.extra keys)
EXTRA_DEFAULTS: dict[str, Any] = {
    "econ_bh_enemy_death_pct": 1.0,        # BA19 % of enemies that die in BH while active
    "econ_gt_kills_per_sec": 7.0,          # BA20 enemies killed per second (GT+) = 7 + eDamage!DL9
    "econ_uwp_lookahead": 5,               # BA21 UW+ lookahead (levels)
    "econ_gb_enemy_death_pct": 1.0,        # BA23 % of enemies that die in GB while active
    "econ_gb_sync_ratio": (1.0, 1.0),      # AY24 : BA24 GB sync desired ratio
    "econ_boss_every": None,               # BA26 boss every N waves (None = from farming tier)
    "econ_eo_tagged_pct": 0.9,             # BA27 extra orb % enemies tagged
    "econ_reachable_mastery_level": None,  # BA28 unowned mastery reachable lab level (None = average)
    "econ_hide_locked_labs": False,        # BA11 hide non-unlocked labs
    "econ_show_labs": "10 level",          # BA12 ("None" hides labs; level limit = settings)
    "econ_show_enhancements": "10 level",  # BA13
    "econ_module_levels": "10 level",      # AO4 / AS4
    "econ_hide_retroactive_discounts": True,  # BA14 (Discount path)
    "econ_ignore_lab_targets": False,      # BA15
    "econ_keep_uw_cd_synced": False,       # BA17
    "econ_ignore_uw_targets": False,       # BA18
    "econ_discount_category": "All Labs",  # eEcon!AI3 (Discount path lab category)
    "econ_sheet_quirks": True,             # reproduce known ROI quirks of the sheet
}

GEN_SUBS = ("Coins / Kill Bonus", "Free Attack Upgrade", "Free Defense Upgrade",
            "Free Utility Upgrade", "Package Chance")
CORE_SUBS = ("Golden Tower - Bonus", "Golden Tower - Duration", "Golden Tower - Cooldown",
             "Black Hole - Duration", "Black Hole - Cooldown", "Spotlight - Angle",
             "Death Wave - Quantity", "Death Wave - Cooldown")

UNIQUE_VALUES = {
    "Black Hole Digestor": (0.03, 0.05, 0.07, 0.10),
    "Galaxy Compressor": (-10, -13, -17, -20),
    "Multiverse Nexus": (20, 10, 1, -10),
}
_RARITY_TIER = ("Epic", "Legendary", "Mythic", "Ancestral")


def _b(v) -> bool:
    if isinstance(v, str):
        return v.strip().lower() in ("1", "true", "yes", "✅")
    return bool(v)


def _i(v, d=0) -> int:
    try:
        return int(float(v))
    except (TypeError, ValueError):
        return d


def _f(v, d=0.0) -> float:
    try:
        if isinstance(v, str):
            v = v.strip().lstrip("x")
        return float(v)
    except (TypeError, ValueError):
        return d


def _unique_value(effect: str, mod: dict | None) -> float:
    """AP6/AT6, AP7/AT7, AP15/AT15: value of a unique effect by rarity."""
    if not mod or effect.lower() not in str(mod.get("name", "")).lower():
        return 0
    r = str(mod.get("rarity", ""))
    for i, w in enumerate(_RARITY_TIER):
        if w in r:
            return UNIQUE_VALUES[effect][i]
    return 0


def _substats(mod: dict | None, names) -> dict[str, float]:
    out = {n: 0.0 for n in names}
    if not mod:
        return out
    lim = D.max_substats(_i(mod.get("level")))
    for s in (mod.get("substats") or [])[:lim]:
        nm = s.get("name")
        for n in names:
            if D._norm(n) == D._norm(nm or ""):
                v = s.get("value")
                out[n] = _f(v) if v is not None else D.substat_value(n, s.get("rarity", ""))
    return out


@dataclass
class EconInputs:
    p: PlayerState
    x: dict = field(default_factory=dict)

    # ---------------------------------------------------------------- build
    @classmethod
    def from_player(cls, p: PlayerState) -> "EconInputs":
        inp = cls(p)
        inp._build()
        return inp

    def extra(self, k):
        return self.p.settings.extra.get(k, EXTRA_DEFAULTS[k])

    def lab(self, name: str) -> int:
        labs = self.p.labs
        if name in labs:
            return _i(labs[name])
        lo = name.lower()
        for k, v in labs.items():
            if k.lower() == lo:
                return _i(v)
        return 0

    def lab_target(self, name: str):
        if _b(self.extra("econ_ignore_lab_targets")):
            return None
        t = self.p.lab_targets
        for k, v in t.items():
            if k.lower() == name.lower() and v not in (None, ""):
                return _i(v)
        return None

    def ws(self, name: str) -> int:
        return _i(self.p.workshop.get(name, 0))

    def wsp(self, name: str) -> int:
        w = self.p.workshop_plus
        return _i(w.get(name, w.get(name + " +", 0)))

    def card(self, name: str) -> dict:
        c = self.p.cards
        for k in (name, name + " Card"):
            if k in c:
                return c[k] or {}
        return {}

    def card_active(self, name: str) -> bool:
        return _b(self.card(name).get("active", False))

    def card_level(self, name: str) -> int:
        return _i(self.card(name).get("level", 1), 1) or 1

    def mastery_owned(self, name: str) -> bool:
        c = self.card(name)
        if "mastery_unlocked" in c:
            return _b(c["mastery_unlocked"])
        return _f(c.get("mastery", 0)) > 0

    def perk(self, name: str) -> bool:
        pk = self.p.perks or {}
        if not _b(pk.get("enabled", True)):
            return False
        return name in (pk.get("active") or [])

    def uw(self, name: str) -> dict:
        return self.p.uws.get(name) or {}

    def uw_own(self, name: str) -> bool:
        u = self.p.uws.get(name)
        return bool(u) and _b(u.get("unlocked", True))

    def uw_level(self, name: str, stat: str) -> int:
        return _i(self.uw(name).get(stat, 0))

    def vault(self, name: str) -> int:
        return _i(self.p.vault.get(name, 0))

    def relic(self, name: str, default=0.0) -> float:
        if name in self.p.relics:
            return _f(self.p.relics[name], default)
        if name in self.p.themes:
            return _f(self.p.themes[name], default)
        return default

    # ---------------------------------------------------------------- constants
    def _build(self):
        p, x = self.p, self.x
        pl = p.player or {}
        tier = _i(pl.get("farming_tier", pl.get("tier", 1)), 1) or 1
        x["tier"] = tier
        cm = pl.get("coin_multiplier", 1)
        x["ase"] = _f(cm, 1.0) or 1.0
        x["tier_mult"] = TIER_MULT[min(max(tier, 1), 24) - 1]
        x["themes"] = self.relic("TS Coin Bonus", 1.0)
        x["relic_coins"] = self.relic("Coins")
        x["base"] = x["ase"] * x["tier_mult"] * x["themes"] * (1 + x["relic_coins"])
        # dissonant echo (utility PBs)
        dp = (pl.get("dissonant_pbs") or {}).get("Utility") or {}
        if isinstance(dp, dict):
            pbs = [_f(dp.get(t, dp.get(f"Tier {t}", dp.get(str(t), 0)))) for t in range(1, 25)]
        else:
            pbs = [_f(v) for v in list(dp)[:24]] + [0.0] * max(0, 24 - len(dp))
        x["pbs"] = tuple(pbs)
        x["pb_cur"] = min(5000.0, pbs[min(max(tier, 1), 24) - 1])
        # workshop
        x["ws_cpk"] = 1 + self.ws("Coin / Kill Bonus") / 100
        x["ws_fu"] = tuple(0.005 * self.ws(n) for n in ("Free Attack Upgrade", "Free Defense Upgrade", "Free Utility Upgrade"))
        x["ws_rpc"] = 0.06 + 0.004 * max(self.ws("Package Chance"), self.ws("Recovery Package Chance"))
        x["relic_fu"] = tuple(self.relic(n) for n in ("Free Attack Upgrade", "Free Defense Upgrade", "Free Utility Upgrade"))
        x["pab"] = self.lab("Package After Boss")
        x["spb_static"] = self.lab("Standard Perks Bonus")
        x["gb_cd_lab"] = self.lab("Gold Bot - Cooldown")
        x["lab_disc"] = self.lab("Labs Coin Discount") * 0.003
        x["lab_speed"] = (1 + self.lab("Labs Speed") * 0.02) * (1 + self.relic("Lab Speed"))
        x["module_disc"] = 0.01 * self.lab("Module Coin Cost")
        # cards
        for key, nm in (("coins", "Coins"), ("eo", "Extra Orb"), ("fu", "Free Upgrades"),
                        ("ws", "Wave Skip"), ("is", "Intro Sprint"),
                        ("wa", "Wave Accelerator")):
            x[f"card_{key}"] = self.card_active(nm)
            x[f"card_{key}_lvl"] = self.card_level(nm)
            x[f"m_{key}"] = self.mastery_owned(nm)
        rp = "Recovery Package Chance" if self.card("Recovery Package Chance") else "Recovery Package"
        x["card_rp"] = self.card_active(rp)
        x["card_rp_lvl"] = self.card_level(rp)
        x["ax_coins"] = 1.1 + x["card_coins_lvl"] * 0.05
        x["ax_fu"] = 0.03 + x["card_fu_lvl"] * 0.01
        x["ax_ws"] = {1: .09, 2: .10, 3: .11, 4: .13, 5: .15, 6: .17, 7: .19}.get(x["card_ws_lvl"], 0)
        x["ax_is"] = {1: 20, 2: 30, 3: 40, 4: 50, 5: 60, 6: 80, 7: 100}.get(x["card_is_lvl"], 0)
        x["ax_rp"] = 0.12 + x["card_rp_lvl"] * 0.03
        x["ax_wa"] = 0.26 + x["card_wa_lvl"] * 0.04
        x["ba33"] = x["card_coins"] and x["m_coins"]
        x["ba35"] = x["card_eo"] and x["m_eo"]
        x["ba37"] = x["card_ws"] and x["m_ws"]
        x["ba39"] = x["card_is"] and x["m_is"]
        x["ba42"] = x["card_wa"] and x["m_wa"]
        x["wave_dur"] = 26 + 9 * ((1 - x["ax_wa"]) if x["card_wa"] else 1)
        # perks
        pk = p.perks or {}
        x["perks_on"] = _b(pk.get("enabled", True))
        x["perk_coin"] = self.perk("All Coin Bonus")
        x["perk_fu"] = self.perk("Free Upgrade Chance for all")
        x["perk_cto"] = self.perk("Coins / - Health")
        x["perk_gt"] = self.perk("Golden Tower Bonus")
        x["perk_bhd"] = self.perk("Black Hole Duration")
        x["perk_dwq"] = self.perk("Wave on Death Wave (Effect Wave)")
        # UWs
        x["has_gt"], x["has_bh"] = self.uw_own("Golden Tower"), self.uw_own("Black Hole")
        x["has_dw"], x["has_sl"] = self.uw_own("Death Wave"), self.uw_own("Spotlight")
        gtp = p.uw_plus.get("Golden Tower") or {}
        x["gt_gc"] = _i(gtp.get("Golden Combo", 0)) if gtp and _b(gtp.get("unlocked", True)) else -1
        x["uws_unlocked"] = _i(pl.get("uws_unlocked", sum(1 for k in p.uws if self.uw_own(k))))
        x["uwp_unlocked"] = _i(pl.get("uwp_unlocked", sum(1 for k, v in p.uw_plus.items() if v and _b(v.get("unlocked", True)))))
        # golden bot
        gb = p.bots.get("Golden Bot") or {}
        x["has_gb"] = bool(gb) and _b(gb.get("unlocked", True))
        x["gb_bonus"] = _f(D.bot_stat("Golden Bot", "Bonus", _i(gb.get("Bonus", 0))), 2.0)
        x["gb_dur"] = _f(D.bot_stat("Golden Bot", "Duration", _i(gb.get("Duration", 0))), 20.0)
        x["gb_cd"] = _f(D.bot_stat("Golden Bot", "Cooldown", _i(gb.get("Cooldown", 0))), 120.0)
        # modules
        gen = p.modules.get("generator") or {}
        core = p.modules.get("core") or {}
        gas = gen.get("assist") or None
        cas = core.get("assist") or None
        x["gen_rarity"] = gen.get("rarity") or ""
        x["gen_ass_rarity"] = (gas or {}).get("rarity") or ""
        x["has_gen_assist"] = bool(gas and gas.get("name"))
        x["has_core_assist"] = bool(cas and cas.get("name"))
        x["ap6"] = _unique_value("Black Hole Digestor", gen)
        x["ap7"] = _unique_value("Galaxy Compressor", gen)
        x["ap15"] = _unique_value("Multiverse Nexus", core)
        x["at6"] = _unique_value("Black Hole Digestor", gas)
        x["at7"] = _unique_value("Galaxy Compressor", gas)
        x["at15"] = _unique_value("Multiverse Nexus", cas)
        x["ap_gen"] = _substats(gen, GEN_SUBS)
        x["ar_gen"] = _substats(gas, GEN_SUBS)
        x["ap_core"] = _substats(core, CORE_SUBS)
        x["ar_core"] = _substats(cas, CORE_SUBS)
        x["gen_level"] = _i(gen.get("level", 0))
        x["gen_ass_level"] = _i((gas or {}).get("level", 0))
        x["stone_bac"] = _i(gen.get("assist_bonus_level", 0))
        x["stone_sac_gen"] = _i(gen.get("assist_substat_level", 0))
        x["stone_sac_core"] = _i(core.get("assist_substat_level", 0))
        # boss wave (BA26)
        be = self.extra("econ_boss_every")
        x["boss_every"] = _f(be) if be else (10 if tier < 14 else {14: 9, 15: 8, 16: 7, 17: 6}.get(tier, 5))
        x["bh_kill"] = _f(self.extra("econ_bh_enemy_death_pct"), 1.0)
        x["gb_kill"] = _f(self.extra("econ_gb_enemy_death_pct"), 1.0)
        x["kps"] = _f(self.extra("econ_gt_kills_per_sec"), 7.0)
        r = self.extra("econ_gb_sync_ratio")
        x["gb_ratio"] = (_f(r[0], 1.0) / (_f(r[1], 1.0) or 1.0)) if isinstance(r, (list, tuple)) else _f(r, 1.0)
        x["eo_tag"] = _f(self.extra("econ_eo_tagged_pct"), 0.9)
        rm = self.extra("econ_reachable_mastery_level")
        if rm is None:
            owned = [k for k in ("coins", "eo", "fu", "ws", "is", "wa") if x[f"m_{k}"]]
            tot = sum(self.lab(k) for k in self.p.labs if k.endswith("Mastery"))
            rm = round(tot / len(owned)) if owned else 0
        x["reach_m"] = D.last_digit(rm)
        x["quirks"] = _b(self.extra("econ_sheet_quirks"))

    # ---------------------------------------------------------------- variables
    def base_levels(self) -> dict:
        x = self.x
        L = {f"lab:{n}": self.lab(n) for n in LAB_MAX}
        L.update({
            "wsp:Coin Bonus": self.wsp("Coin Bonus"), "wsp:Free Upgrades": self.wsp("Free Upgrades"),
            "mod:gen": x["gen_level"], "mod:gen_assist": x["gen_ass_level"],
            "uw:gt_mult": self.uw_level("Golden Tower", "Multiplier"),
            "uw:gt_dur": self.uw_level("Golden Tower", "Duration"),
            "uw:gt_cd": self.uw_level("Golden Tower", "Cooldown"),
            "uw:gt_gc": x["gt_gc"],
            "uw:bh_dur": self.uw_level("Black Hole", "Duration"),
            "uw:bh_cd": self.uw_level("Black Hole", "Cooldown"),
            "uw:dw_qty": self.uw_level("Death Wave", "Quantity"),
            "uw:dw_cd": self.uw_level("Death Wave", "Cooldown"),
            "uw:sl_angle": self.uw_level("Spotlight", "Angle"),
            "uw:sl_qty": self.uw_level("Spotlight", "Quantity"),
            "uw:cd_sync": 0,
            "stone:bac": x["stone_bac"], "stone:sac_gen": x["stone_sac_gen"], "stone:sac_core": x["stone_sac_core"],
            "tier:bhd": _tier_of("Black Hole Digestor", x["at6"]),
            "tier:gcomp": _tier_of("Galaxy Compressor", x["at7"]),
            "tier:mvn": _tier_of("Multiverse Nexus", x["at15"]),
            "vault:Coins / Kill": self.vault("Coins / Kill"),
            "vault:Free Attack Upgrade": self.vault("Free Attack Upgrade"),
            "vault:Free Defense Upgrade": self.vault("Free Defense Upgrade"),
            "vault:Free Utility Upgrade": self.vault("Free Utility Upgrade"),
            "vault:Golden Tower Bonus": self.vault("Golden Tower Bonus"),
        })
        return L


def _tier_of(effect: str, value) -> int:
    vals = UNIQUE_VALUES[effect]
    for i, v in enumerate(vals):
        if round(float(value), 4) == round(float(v), 4) and value != 0:
            return i + 1
    return 0


def tier_value(effect: str, tier: int, current) -> float:
    if tier <= 0:
        return current
    return UNIQUE_VALUES[effect][min(tier, 4) - 1]


# ==================================================================== formulas

def epc_cpk(ws_val, lab_lvl, stone_sac, lab_sac, prim, ass, wse, has_perk, spb, has_cto, ito, vault):
    sac = (1 + stone_sac + lab_sac) * 0.01
    perk = (1 + 0.15 * 5) * (1 + 0.01 * spb) if has_perk else 1
    cto = 1.8 * (1 + 0.01 * ito) if has_cto else 1
    return (ws_val * (1 + 0.02 * lab_lvl) + prim + ass * sac) * (1 + 0.01 * wse) ** 2 * perk * cto * (1 + vault * 0.05)


def epc_fup(ws_val, has_card, card_val, has_perk, spb, stone_sac, lab_sac, prim, ass, wse, relic, vault):
    card = card_val if has_card else 0
    perk = 0.05 * 5 * (1 + 0.01 * spb) if has_perk else 0
    sac = (1 + stone_sac + lab_sac) * 0.01
    return (ws_val + card + perk + prim + ass * sac) * (1 + 0.01 * wse) * (1 + relic) * (1 + vault * 0.05)


def epc_gcomp(ws_val, lab_lvl, has_card, card_val, stone_sac, lab_sac, prim, ass, pab, boss, gcomp, wave_dur):
    sac = (1 + stone_sac + lab_sac) * 0.01
    rpc = ws_val + 0.002 * lab_lvl + (card_val if has_card else 0) + prim + ass * sac
    rpcb = (rpc * (boss - 1) + 1) / boss if pab == 1 else rpc
    ptg = -(0 if gcomp == 0 else gcomp * rpcb)
    return 1 - ptg / (wave_dur + ptg)


def _sac(stone, lab):
    return (1 + stone + lab) * 0.01


def epc_mvn(mvn, assmvn, gtcd, bhcd, dwcd, uwcount):
    if mvn + assmvn == 0:
        return 0
    cd = (gtcd + bhcd + dwcd) / uwcount + (mvn if mvn != 0 else assmvn)
    if cd % 1 == 0.5:
        f = math.floor(cd)
        return f if f % 2 == 0 else math.ceil(cd)
    return D.sheets_round(cd)


@lru_cache(maxsize=4096)
def ttg_disso(pb_cur, pbs, echo):
    def w(v):
        return (min(5000.0, float(v)) / 5000.0) ** 1.75
    cur = w(pb_cur)
    others = sum(w(v) for v in pbs) - cur
    return 1 + 2 * (others * ((echo + 1) * 0.005) + cur)


def module_bonus(prim_b, prim_lab, has_ass, ass_b, stone_bac, lab_bac):
    a = ((ass_b - 1) * (1 + stone_bac + lab_bac) * 0.01 + 1) if has_ass else 1
    return ((prim_b - 1) * (1 + prim_lab / 100) + 1) * a


@lru_cache(maxsize=65536)
def epc_sync(hasgt, gtm, gtd, gtcd, gtgc, hasbh, bhm, bhd, bhcd, hasdw, dwm, dwd, dwcd, hasgb, gbm, gbd, gbcd):
    """EPC_SYNC: average product of the UW multipliers over the common period."""
    n = {"gt": int(gtcd) if hasgt else 1, "bh": int(bhcd) if hasbh else 1,
         "dw": int(dwcd) if hasdw else 1, "gb": int(gbcd) if hasgb else 1}
    has = {"gt": hasgt, "bh": hasbh, "dw": hasdw, "gb": hasgb}
    dur = {"gt": gtd, "bh": bhd, "dw": dwd, "gb": gbd}
    mul = {"gt": gtm * gtgc, "bh": bhm, "dw": dwm, "gb": gbm}
    blocks = {}
    for k in n:
        if not has[k]:
            continue
        nk = max(n[k], 0)
        w = max([math.gcd(nk, n[j]) for j in n if j != k and has[j]] + [1])
        # vec[i] = 1 for i+1 <= nk - dur, else mul (i = 0..nk-1); WRAPCOLS(vec, w) + BYROW(AVERAGE):
        # row r = mean of vec[r::w] (computed by counting instead of building vec)
        if nk == 0:
            continue
        t = max(0, math.floor(nk - dur[k]))
        row = []
        for r in range(w):
            cnt = len(range(r, nk, w))
            if cnt == 0:
                continue
            st = r if r >= t else r + -(-(t - r) // w) * w
            nm = len(range(st, nk, w))
            row.append(((cnt - nm) + nm * mul[k]) / cnt)
        blocks[k] = row
    if not blocks:
        return 1.0
    const = 1.0
    rows = []
    for b in blocks.values():
        if len(b) == 1 or min(b) == max(b):
            const *= b[0]
        else:
            rows.append(b)
    if not rows:
        return const
    period = 1
    for b in rows:
        period = period * len(b) // math.gcd(period, len(b))
    acc = rows[0] * (period // len(rows[0]))
    for b in rows[1:]:
        acc = list(map(operator.mul, acc, b * (period // len(b))))
    return const * sum(acc) / period


# ==================================================================== state

def _lab(L, name):
    return L.get(f"lab:{name}", 0)


def econ_state(inp: EconInputs, L: dict) -> dict:
    """One row of eEcon!CS:DV for variable levels L (merged with base levels)."""
    x = inp.x
    lab = lambda n: _lab(L, n)  # noqa: E731
    s: dict[str, float] = {}
    spb = lab("Standard Perks Bonus")
    sac_g_st, sac_g_lab = L["stone:sac_gen"], lab("Assist Module Substats - Generator")
    sac_c_st, sac_c_lab = L["stone:sac_core"], lab("Assist Module Substats - Core")
    ap, ar = x["ap_gen"], x["ar_gen"]
    cp, cr = x["ap_core"], x["ar_core"]
    at6 = tier_value("Black Hole Digestor", L["tier:bhd"], x["at6"])
    at7 = tier_value("Galaxy Compressor", L["tier:gcomp"], x["at7"])
    at15 = tier_value("Multiverse Nexus", L["tier:mvn"], x["at15"])
    s["at6"], s["at7"], s["at15"] = at6, at7, at15

    s["disso"] = ttg_disso(x["pb_cur"], x["pbs"], lab("Dissonant Echo - Utility"))
    s["cpk"] = epc_cpk(x["ws_cpk"], lab("Coins / Kill Bonus"), sac_g_st, sac_g_lab,
                       ap["Coins / Kill Bonus"], ar["Coins / Kill Bonus"], L["wsp:Coin Bonus"],
                       x["perks_on"] and x["perk_coin"], spb, x["perks_on"] and x["perk_cto"],
                       lab("Improve Trade-off Perks"), L["vault:Coins / Kill"])
    fl = flags(inp, L)
    s["card"] = (x["ax_coins"] * ((1 + 0.03 * (1 + lab("Coins Mastery"))) if fl["ba33"] else 1)) if x["card_coins"] else 1
    s["eom"] = (1 + 0.04 * (1 + lab("Extra Orb Mastery")) * min(1, x["eo_tag"])) if fl["ba35"] else 1
    s["ws_fup"] = D.ws_fup(x["card_ws"], x["card_ws_lvl"], fl["ba37"], lab("Wave Skip Mastery"))
    s["bhdig"] = bh_digestor(inp, L, s["ws_fup"], card=(x["card_fu"], x["ax_fu"]), at6=at6)
    s["gen"] = module_bonus(D.modstat("generator", x["gen_rarity"], L["mod:gen"]),
                            lab("Primary Module Bonus - Generator"), x["has_gen_assist"],
                            D.modstat("generator", x["gen_ass_rarity"], L["mod:gen_assist"]),
                            L["stone:bac"], lab("Assist Module Bonus - Generator"))
    s["cz"] = x["base"] * s["disso"] * s["cpk"] * s["card"] * s["eom"] * s["bhdig"] * s["gen"]
    gcomp_v = x["ap7"] + at7
    s["gcomp"] = epc_gcomp(x["ws_rpc"], lab("Recovery Package Chance"), x["card_rp"], x["ax_rp"],
                           sac_g_st, sac_g_lab, ap["Package Chance"], ar["Package Chance"],
                           x["pab"], x["boss_every"], gcomp_v, x["wave_dur"])
    has_gt, has_bh, has_dw, has_sl, has_gb = x["has_gt"], x["has_bh"], x["has_dw"], x["has_sl"], x["has_gb"]
    sacc = _sac(sac_c_st, sac_c_lab)

    gt_cd_lvl, bh_cd_lvl, dw_cd_lvl = L["uw:gt_cd"], L["uw:bh_cd"], L["uw:dw_cd"]
    if L.get("uw:cd_sync"):
        gt_cd_lvl, bh_cd_lvl, dw_cd_lvl = uw_cd_sync_levels(inp, L)
    gtcd1 = (300 - 10 * gt_cd_lvl + cp["Golden Tower - Cooldown"] + cr["Golden Tower - Cooldown"] * sacc) if has_gt else 0
    bhcd1 = (200 - 10 * bh_cd_lvl + cp["Black Hole - Cooldown"] + cr["Black Hole - Cooldown"] * sacc) if has_bh else 0
    dwcd1 = (300 - 10 * dw_cd_lvl + cp["Death Wave - Cooldown"] + cr["Death Wave - Cooldown"] * sacc) if has_dw else 0
    uwc = sum((has_gt, has_bh, has_dw))
    mvn_on = x["ap15"] + at15 != 0
    s["mvn"] = epc_mvn(x["ap15"], at15, gtcd1, bhcd1, dwcd1, uwc) if (mvn_on and uwc) else 0
    s["gtb"] = (5 + 0.8 * L["uw:gt_mult"] + 0.15 * lab("Golden Tower Bonus")) * (1.5 if x["perks_on"] and x["perk_gt"] else 1) \
        + (cp["Golden Tower - Bonus"] + cr["Golden Tower - Bonus"] * sacc) * (1 + L["vault:Golden Tower Bonus"] * 0.01)
    s["gtd"] = 15 + L["uw:gt_dur"] + lab("Golden Tower Duration") + cp["Golden Tower - Duration"] + cr["Golden Tower - Duration"] * sacc
    cdv = lambda base: D.sheets_round((s["mvn"] if mvn_on else math.floor(base)) * s["gcomp"], 1)  # noqa: E731
    s["gtc"] = cdv(gtcd1)
    gc = L["uw:gt_gc"]
    s["gtgc"] = (1 + 0.0003 * (1 + gc)) ** (x["kps"] * s["gtd"]) if gc >= 0 else 1
    s["bhcb"] = (0.5 * lab("Black Hole Coin Bonus")) * x["bh_kill"] + 1
    s["bhd"] = 15 + L["uw:bh_dur"] + (12 if x["perks_on"] and x["perk_bhd"] else 0) + cp["Black Hole - Duration"] + cr["Black Hole - Duration"] * sacc
    s["bhc"] = cdv(bhcd1)
    s["dwcb"] = 1.5 + 0.05 * lab("Death Wave Coin Bonus")
    s["dwq"] = (1 + L["uw:dw_qty"] + (1 if x["perks_on"] and x["perk_dwq"] else 0) + cp["Death Wave - Quantity"]
                + math.floor(cr["Death Wave - Quantity"] * sacc)) * 4
    s["dwc"] = cdv(dwcd1)
    s["gbb"] = (x["gb_bonus"] - 1) * x["gb_kill"] + 1
    s["gbd"] = x["gb_dur"] + lab("Gold Bot - Duration") / 2
    s["gbc"] = gb_cooldown(inp, (s["gtc"] if has_gt else 0, s["bhc"] if has_bh else 0, s["dwc"] if has_dw else 0), uwc, gcomp_v)
    tm = tmult(inp, at7)
    s["tmult"] = tm

    def eff(d, c):
        cd = 1 if d >= c else c * tm
        return min(d * tm, cd), cd
    gtd_, gtc_ = eff(s["gtd"], s["gtc"])
    bhd_, bhc_ = eff(s["bhd"], s["bhc"])
    dwd_, dwc_ = eff(s["dwq"], s["dwc"])
    gbd_, gbc_ = eff(s["gbd"], s["gbc"])
    s["sync"] = epc_sync(bool(has_gt), s["gtb"], gtd_, gtc_, s["gtgc"], bool(has_bh), s["bhcb"], bhd_, bhc_,
                         bool(has_dw), s["dwcb"], dwd_, dwc_, bool(has_gb), s["gbb"], gbd_, gbc_)
    s["slcb"] = 1 + 0.1 * lab("Spotlight Coin Bonus")
    s["sla"] = 30 + L["uw:sl_angle"] + cp["Spotlight - Angle"] + cr["Spotlight - Angle"] * sacc + 4
    s["slq"] = 1 + L["uw:sl_qty"]
    s["spot"] = (1 + (s["slcb"] - 1) * min(1, s["sla"] * s["slq"] / 360)) if has_sl else 1
    s["wave"] = wave_boost(inp, lab("Wave Skip Mastery"), lab("Intro Sprint Mastery"), lab("Wave Accelerator Mastery"), fl=fl)
    s["eecon"] = s["cz"] * s["sync"] * s["spot"] * s["wave"]
    return s


MASTERY_KEYS = {"coins": "ba33", "eo": "ba35", "ws": "ba37", "is": "ba39", "wa": "ba42"}


def flags(inp: EconInputs, L: dict) -> dict:
    """Card mastery flags BA33..BA42 = card active AND (mastery owned OR unlocked in the Stones path)."""
    x = inp.x
    return {f: bool(x[f"card_{k}"] and (x[f"m_{k}"] or L.get(f"unlock:{k}", 0))) for k, f in MASTERY_KEYS.items()}


def tmult(inp: EconInputs, at7) -> float:
    """eEcon!CS8 (the '>0' test never fires for Galaxy Compressor, kept as in the sheet)."""
    x = inp.x
    return 10 if x["ap7"] + x["at7"] > 0 else (2 if x["has_gb"] else 1)


def free_upgrades(inp: EconInputs, L: dict, card, spb=None, sac_lab=None, sac_st=None, wse=None) -> float:
    x = inp.x
    spb = _lab(L, "Standard Perks Bonus") if spb is None else spb
    sac_lab = _lab(L, "Assist Module Substats - Generator") if sac_lab is None else sac_lab
    sac_st = L["stone:sac_gen"] if sac_st is None else sac_st
    wse = L["wsp:Free Upgrades"] if wse is None else wse
    ap, ar = x["ap_gen"], x["ar_gen"]
    tot = 0.0
    for i, n in enumerate(("Free Attack Upgrade", "Free Defense Upgrade", "Free Utility Upgrade")):
        tot += epc_fup(x["ws_fu"][i], card[0], card[1], x["perks_on"] and x["perk_fu"], spb, sac_st, sac_lab,
                       ap[n], ar[n], wse, x["relic_fu"][i], L[f"vault:{n}"])
    return tot


def bh_digestor(inp: EconInputs, L: dict, wsf: float, card, at6) -> float:
    x = inp.x
    if x["ap6"] + at6 == 0:
        return 1.0
    fu = free_upgrades(inp, L, card) * (x["ap6"] if x["ap6"] != 0 else at6)
    return 1 + fu * wsf


def gb_cooldown(inp: EconInputs, cds, uwc, gcomp_v) -> float:
    """eEcon!DO5."""
    x = inp.x
    base = x["gb_cd"] - x["gb_cd_lab"]
    if gcomp_v != 0:
        return base
    if uwc == 0:
        return 120.0
    avg = sum(cds) / uwc
    if max(cds) != avg:
        return base
    return min(max(50, avg * x["gb_ratio"]), 120 - x["gb_cd_lab"])


def wave_boost(inp: EconInputs, l_wsm, l_ism, l_wam, *, fl=None, ws_override=None,
               wa_on=None, is_on=None, is_card=None, ws_m=None) -> float:
    """eEcon!DU5: 6500 / (WAm - IS - WSm)."""
    x = inp.x
    fl = fl or {k: x[k] for k in MASTERY_KEYS.values()}
    wa_on = fl["ba42"] if wa_on is None else wa_on
    is_on = fl["ba39"] if is_on is None else is_on
    is_card = x["card_is"] if is_card is None else is_card
    ws_m = fl["ba37"] if ws_m is None else ws_m
    wam = 6500 / ((1 + 0.1 * (1 + l_wam)) if wa_on else 1)
    ax38 = x["ax_is"]
    if is_card:
        extra = 180 * (1 + l_ism) - ax38
        is_ = ax38 - (1 + ax38 / 10) + ((extra - extra / 10) if is_on else 0)
        isd = ax38 + (extra if is_on else 0)
    else:
        is_ = isd = 0
    if ws_override is None:
        ws = D.wsm(x["card_ws"], x["card_ws_lvl"], ws_m, l_wsm, wam, isd)
    else:
        ws = ws_override(wam, isd)
    return 6500 / (wam - is_ - ws)


def uw_cd_sync_levels(inp: EconInputs, L: dict):
    """Levels of GT/BH/DW cooldown after `uw:cd_sync` steps of "UW CD" (Stones path).

    Each step lowers the longest UW cooldown (CC) by 10 s; every owned UW whose
    cooldown equals the current maximum gets one level (eEcon Stones!BU6/BX6/BZ6)."""
    x = inp.x
    gt, bh, dw = L["uw:gt_cd"], L["uw:bh_cd"], L["uw:dw_cd"]
    for _ in range(int(L.get("uw:cd_sync", 0))):
        cc = max(300 - 10 * gt if x["has_gt"] else 0, 200 - 10 * bh if x["has_bh"] else 0,
                 300 - 10 * dw if x["has_dw"] else 0)
        g, b, d = x["has_gt"] and cc == 300 - 10 * gt, x["has_bh"] and cc == 200 - 10 * bh, x["has_dw"] and cc == 300 - 10 * dw
        gt, bh, dw = gt + g, bh + b, dw + d
    return gt, bh, dw


def uw_cd_max(inp: EconInputs, L: dict) -> float:
    """eEcon Stones!CC: longest UW cooldown (from the linear formula)."""
    x = inp.x
    gt, bh, dw = uw_cd_sync_levels(inp, L) if L.get("uw:cd_sync") else (L["uw:gt_cd"], L["uw:bh_cd"], L["uw:dw_cd"])
    return max(300 - 10 * gt if x["has_gt"] else 0, 200 - 10 * bh if x["has_bh"] else 0,
               300 - 10 * dw if x["has_dw"] else 0)
