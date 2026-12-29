"""«Синхронизация» (Economy): Golden Tower, Death Wave, Black Hole and Golden Bot
firing together.

Synced: GT and DW have the same cooldown T, BH and Golden Bot have the same
cooldown and it divides T, so every GT / DW call comes with a BH and a bot call. The page lists
every further synced set down to the shortest cooldowns (BH / bot 50 s). The effect is
the number of such synced calls in a run of RUN_WAVES waves (and the eEcon sync
multiplier, EPC_SYNC, for the same cooldowns).

Not synced: the goal is the cheapest synced set reachable from the current
levels (cooldowns only go down). Synced: the goal is the cheapest synced set
with a shorter T, i.e. more synced calls per run; for GT = DW = 2 * BH = 2 * bot
that is BH and bot 10 s lower.

Cooldowns: UW table value at the level + the core module's cooldown substats
(eEcon CS row); bot = medal value - 1 s per "Gold Bot - Cooldown" lab level.
For the bot an exact cooldown is reached with medals first, about two medal
upgrades per 10 s, the rest with the lab (as in the bot cooldown calculator).
Galaxy Compressor / Multiverse Nexus shift cooldowns during the run: noted, not modelled."""
from __future__ import annotations

import math

from .paths import econ_calc as C
from .player import PlayerState
from .profile import lab_coin_discount, lab_speed_multiplier, src

RUN_WAVES = 6000
GB_LAB = "Gold Bot - Cooldown"
UWS = (("gt", "Golden Tower", "Golden Tower - Cooldown"), ("dw", "Death Wave", "Death Wave - Cooldown"),
       ("bh", "Black Hole", "Black Hole - Cooldown"))
EPS = 0.05


def _r(v: float) -> float:
    return round(v, 2)


def _uw_options(tbl: dict, cur: int, off: float) -> dict[float, tuple[int, float]]:
    """actual cooldown -> (level, stones from the current level), levels >= cur."""
    vals, costs = tbl["value"], tbl.get("cost") or []
    out, stones = {}, 0.0
    for lv in range(cur, len(vals)):
        if lv > cur:
            c = costs[lv] if lv < len(costs) else None
            if not isinstance(c, (int, float)):
                break
            stones += c
        out.setdefault(_r(vals[lv] + off), (lv, stones))
    return out


def _gb_options(p: PlayerState, lab_cur: int):
    """actual bot cooldown -> (medal level, medals, lab level, lab coins, lab seconds)."""
    t = src("bots/bot_upgrades.json")["groups"]["Golden Bot"]["Cooldown"]
    vals, costs = t["value"], t.get("cost") or []
    lab = src("laboratory/lab_levels.json")["labs"].get(GB_LAB, {})
    lab_max = src("laboratory/labs.json")["labs"].get(GB_LAB, {}).get("max_level") or len(lab.get("cost") or [])
    disc = lab_coin_discount(p)
    speed = lab_speed_multiplier(p) * max(p.settings.lab_speedup, 1.0)
    m_cur = int((p.bots.get("Golden Bot") or {}).get("Cooldown", 0) or 0)
    medal = [(m_cur, 0.0)]
    for m in range(m_cur + 1, len(vals)):
        c = costs[m] if m < len(costs) else None
        if not isinstance(c, (int, float)) or vals[m] == vals[m - 1]:
            break
        medal.append((m, medal[-1][1] + c))
    lab_cum = [(0.0, 0.0)]
    for i in range(lab_cur, lab_max):
        c = (lab.get("cost") or [0] * (i + 1))[i] if i < len(lab.get("cost") or []) else 0
        d = (lab.get("duration_s") or [0] * (i + 1))[i] if i < len(lab.get("duration_s") or []) else 0
        lab_cum.append((lab_cum[-1][0] + c * (1 - disc), lab_cum[-1][1] + d / speed))
    now = vals[m_cur] - lab_cur
    out = {}
    for m, med in medal:
        for j, (coins, secs) in enumerate(lab_cum):
            v = _r(vals[m] - lab_cur - j)
            # medals first: ~2 medal upgrades (6 s) per 10 s, the lab does the rest
            want = math.floor((now - v) / 5)
            score = (abs((m - m_cur) - want), med, coins)
            if v not in out or score < out[v][0]:
                out[v] = (score, (m, med, lab_cur + j, coins, secs))
    return {v: o[1] for v, o in out.items()}, vals[m_cur] - lab_cur, m_cur


def _synced_calls(cds: dict[str, float], run_s: float) -> int:
    """GT calls in the run at which DW, BH and the bot fire too (all start at 0)."""
    t, n, T = 0.0, 0, cds["gt"]
    if T <= 0:
        return 0
    while t <= run_s:
        if all(min(t % cds[k], cds[k] - t % cds[k]) < EPS for k in ("dw", "bh", "gb") if cds[k] > 0):
            n += 1
        t += T
    return n


def _is_synced(cds: dict[str, float]) -> bool:
    T = cds["gt"]
    if abs(T - cds["dw"]) > EPS or abs(cds["bh"] - cds["gb"]) > EPS:
        return False
    return all(abs(T / cds[k] - round(T / cds[k])) < 1e-3 for k in ("bh", "gb"))


def build_sync(p: PlayerState) -> dict:
    inp = C.EconInputs.from_player(p)
    x = inp.x
    have = {"gt": x["has_gt"], "dw": x["has_dw"], "bh": x["has_bh"], "gb": x["has_gb"]}
    missing = [n for k, n in (("gt", "Golden Tower"), ("dw", "Death Wave"), ("bh", "Black Hole"), ("gb", "Golden Bot"))
               if not have[k]]
    if missing:
        return {"error": "Для синхронизации нужны открытые " + ", ".join(missing) + "."}
    L = inp.base_levels()
    s = C.econ_state(inp, L)
    sacc = C._sac(L["stone:sac_core"], L.get("lab:Assist Module Substats - Core", 0))
    cp, cr = x["ap_core"], x["ar_core"]
    groups = src("uws/uw_upgrades.json")["groups"]
    opts, now, levels = {}, {}, {}
    for k, uw, stat in UWS:
        off = cp.get(stat, 0) + cr.get(stat, 0) * sacc
        lv = int((p.uws.get(uw) or {}).get("Cooldown", 0) or 0)
        opts[k] = _uw_options(groups[uw]["Cooldown"], lv, off)
        now[k], levels[k] = _r(groups[uw]["Cooldown"]["value"][lv] + off), lv
    lab_cur = int(p.labs.get(GB_LAB, 0) or 0)
    opts["gb"], now["gb"], m_cur = _gb_options(p, lab_cur)
    now["gb"] = _r(now["gb"])

    run_s = RUN_WAVES * x["wave_dur"]
    tm = C.tmult(inp, s["at7"])

    def eff(d, c):
        cd = 1 if d >= c else c * tm
        return min(d * tm, cd), cd

    def sync_mult(cds):
        gtd, gtc = eff(s["gtd"], cds["gt"])
        bhd, bhc = eff(s["bhd"], cds["bh"])
        dwd, dwc = eff(s["dwq"], cds["dw"])
        gbd, gbc = eff(s["gbd"], cds["gb"])
        return C.epc_sync(True, s["gtb"], gtd, gtc, s["gtgc"], True, s["bhcb"], bhd, bhc,
                          True, s["dwcb"], dwd, dwc, True, s["gbb"], gbd, gbc)

    synced = _is_synced(now)
    T_now = now["gt"]
    # GT : BH stays as it is when synced (180/90 -> 160/80 -> ... -> 100/50), else 1 : 1 or 2 : 1
    ratios = {round(T_now / now["bh"])} if synced else {1, 2}
    configs = []                      # cheapest synced set for every reachable T, longest T first
    for T in sorted(set(opts["gt"]) & set(opts["dw"]), reverse=True):
        if T > T_now + EPS or (synced and T >= T_now - EPS):
            continue
        bh = [v for v in opts["bh"] if v > 0 and abs(T / v - round(T / v)) < 1e-3]
        gb = [v for v in opts["gb"] if v > 0 and abs(T / v - round(T / v)) < 1e-3]
        both = sorted((v for v in set(bh) & set(gb) if round(T / v) in ratios), reverse=True)
        if not both:
            continue
        configs.append({"gt": T, "dw": T, "bh": both[0], "gb": both[0]})   # longest = cheapest
    def state(cds):
        return {"cd": cds, "calls": {k: int(run_s // cds[k]) + 1 for k in cds},
                "synced_calls": _synced_calls(cds, run_s), "sync_mult": sync_mult(cds)}

    out = {"run_waves": RUN_WAVES, "run_s": run_s, "synced": synced, "now": state(now),
           "levels": {**levels, "gb_medal": m_cur, "gb_lab": lab_cur}, "goal": None, "steps": [],
           "note": "Galaxy Compressor / Multiverse Nexus сдвигают кулдауны во время рана — здесь не учтено."
           if (x["ap7"] + s["at7"] or s["mvn"]) else None}
    if not configs:
        return out
    medal_cd = src("bots/bot_upgrades.json")["groups"]["Golden Bot"]["Cooldown"]["value"]

    def path_to(goal):
        steps = []
        for k, uw, _ in UWS:
            lv, stones = opts[k][goal[k]]
            if lv > levels[k]:
                steps.append({"what": f"{uw} · Cooldown", "kind": "uw", "from": levels[k], "to": lv,
                              "cd_from": now[k], "cd_to": goal[k], "stones": stones})
        m, med, lab_to, coins, secs = opts["gb"][goal["gb"]]
        if m > m_cur:
            steps.append({"what": "Golden Bot · Cooldown (медали)", "kind": "bot", "from": m_cur, "to": m,
                          "cd_from": medal_cd[m_cur], "cd_to": medal_cd[m], "medals": med})
        if lab_to > lab_cur:
            steps.append({"what": f"Лаба «{GB_LAB}»", "kind": "lab", "from": lab_cur, "to": lab_to,
                          "coins": coins, "seconds": secs})
        total = {"stones": sum(st.get("stones", 0) for st in steps),
                 "medals": sum(st.get("medals", 0) for st in steps),
                 "coins": sum(st.get("coins", 0) for st in steps),
                 "seconds": sum(st.get("seconds", 0) for st in steps)}
        return steps, total

    base = out["now"]["sync_mult"]
    chain = []
    for cfg in configs:
        st = state(cfg)
        st["gain_pct"] = (st["sync_mult"] / base - 1) * 100
        st["steps"], st["total"] = path_to(cfg)
        chain.append(st)
    out["chain"] = chain
    out["goal"] = chain[0]
    out["steps"], out["total"] = chain[0]["steps"], chain[0]["total"]
    return out
