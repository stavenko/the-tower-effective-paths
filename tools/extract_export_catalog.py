"""Build data/sources/game_export/export_catalog.json: how the positions of the
game's official JSON export (tool_export.json, "External Tools Export") map
to the names used by this app.

Usage:
    python tools/extract_export_catalog.py <TheTowerSDK checkout> [out.json]

The index tables come from TheTowerSDK (https://github.com/TmRxJD/TheTowerSDK,
MIT License, Copyright (c) 2026 TmRxJD): its game asset dump
(src/data/assets/data.ts) and import catalogs. The SDK is only READ: its
TypeScript data literals are converted to JSON here, no SDK code is run.

Every name is resolved to the canonical names of app/player.py (lab names of
DVT_Laboratory, workshop names of the paths, card names of cards.json, ...).
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"


# ---------------------------------------------------------------- TS literals

def find_block(src: str, name: str) -> str | None:
    """Text of `export const <name> = [...]` / `{...}` (comments and strings skipped)."""
    m = re.search(r"export const %s\b[^=]*=\s*" % re.escape(name), src)
    if not m:
        return None
    i = m.end()
    depth, j, q = 0, i, None
    while j < len(src):
        c = src[j]
        if q:
            if c == "\\":
                j += 2
                continue
            if c == q:
                q = None
        elif src.startswith("//", j):
            j = src.index("\n", j)
            continue
        elif src.startswith("/*", j):
            j = src.index("*/", j) + 2
            continue
        elif c in "'\"`":
            q = c
        elif c in "[{":
            depth += 1
        elif c in "]}":
            depth -= 1
            if depth == 0:
                return src[i:j + 1]
        j += 1
    return None


def literal_to_json(lit: str):
    """Pure data TS literal (single-quoted strings, trailing commas) -> Python."""
    out, i, n = [], 0, len(lit)
    while i < n:
        c = lit[i]
        if c in "'\"":
            q, j, buf = c, i + 1, []
            while lit[j] != q:
                if lit[j] == "\\":
                    nx = lit[j + 1]
                    buf.append({"n": "\n", "t": "\t"}.get(nx, nx))
                    j += 2
                else:
                    buf.append(lit[j])
                    j += 1
            out.append(json.dumps("".join(buf)))
            i = j + 1
        elif lit.startswith("//", i):
            i = lit.index("\n", i)
        elif lit.startswith("/*", i):
            i = lit.index("*/", i) + 2
        else:
            out.append(c)
            i += 1
    s = "".join(out)
    s = re.sub(r"([{,]\s*)([A-Za-z_$][\w$]*)\s*:", r'\1"\2":', s)
    s = re.sub(r",(\s*[\]}])", r"\1", s)
    s = re.sub(r"\bundefined\b", "null", s)
    return json.loads(s)


def const(sdk: Path, rel: str, name: str):
    block = find_block((sdk / rel).read_text(encoding="utf-8"), name)
    if block is None:
        raise SystemExit(f"{name} not found in {rel}")
    return literal_to_json(block)


def ours(rel: str):
    return json.loads((DATA / rel).read_text(encoding="utf-8"))


def norm(s: str) -> str:
    return re.sub(r"[^a-z0-9]", "", s.lower())


# ---------------------------------------------------------------- name tables

# game research name -> DVT_Laboratory name, where they differ (beyond case /
# punctuation). Same list as TheTowerSDK src/save/ids/import.ts, reversed.
LAB_ALIASES = {
    "Super Crit Mult": "Super Crit Multi",
    "Orbs Boss Hit": "Orb Boss Hit",
    "Missiles Despawn Time": "Missile Despawn Time",
    "Missiles Radius": "Missile Radius",
    "Golden Bot - Cooldown": "Gold Bot - Cooldown",
    "Golden Bot - Duration": "Gold Bot - Duration",
    "Amplify Bot - Cooldown": "Amp Bot - Cooldown",
    "Amplify Bot - Duration": "Amp Bot - Duration",
    "Module Shard Cost": "Module Shards Cost",
    "Swamp Rend - Basic Enemies": "Swamp Rend",
    "Card Presets": "Presets",
    # card masteries are the labs "<card name> Mastery" (app/player.py)
    "Recovery Package Mastery": "Recovery Package Chance Mastery",
}

# game workshop name -> the paths' workshop name
WS_ALIASES = {
    "Attack Range": "Range",
    "Super Crit Chance": "Super Critical Chance",
    "Super Crit Mult": "Super Critical Mult",
    "Coins / Kill Bonus": "Coin / Kill Bonus",
}

# game workshop enhancement name -> WS+ name (DVT_Workshop "Workshop +")
WSP_ALIASES = {
    "Damage/meter +": "Damage/Meter",
    "Enemy Level Skip +": "Enemy Level Skips",
}

# module substat cluster label -> DVT_Modules substat name
SUBSTAT_ALIASES = {"Multishot Chance": "MultiShot Chance"}

# MODULE_RARITIES of the SDK (CurrentRarity - 1), spelled as the paths read
# them: first word = rarity, "Ancestral N*" = stars.
MODULE_RARITIES = ["Common", "Rare", "Rare +", "Epic", "Epic +", "Legendary",
                   "Legendary +", "Mythic", "Mythic +", "Ancestral", "Ancestral 1*",
                   "Ancestral 2*", "Ancestral 3*", "Ancestral 4*", "Ancestral 5*"]

# game UW slot order (ultimateWeaponLevel = 3 base stats per slot)
UW_ORDER = ["Chain Lightning", "Smart Missiles", "Death Wave", "Chrono Field",
            "Inner Land Mines", "Golden Tower", "Poison Swamp", "Black Hole",
            "Spotlight", "The Dome"]


def build(sdk: Path) -> dict:
    assets = const(sdk, "src/data/assets/data.ts", "TOWER_ASSET_TABLES")
    meta = const(sdk, "src/save/catalogs/indexes.data.ts", "IMPORT_CATALOG_META")
    chips = const(sdk, "src/save/catalogs/indexes.data.ts", "GUARDIAN_CHIP_SLOT_CATALOG")
    info = const(sdk, "src/data/modules/info.data.ts", "MODULE_INFO_CATALOG")
    clusters = const(sdk, "src/data/modules/enums.data.ts", "MODULE_SUBSTATS_CLUSTER")
    eff_rar = const(sdk, "src/data/modules/enums.data.ts", "MODULE_EFFECT_RARITY_ROWS")
    v_harmony = const(sdk, "src/data/generated/vault-v29.generated.ts", "VAULT_V29_HARMONY")
    v_power = const(sdk, "src/data/generated/vault-v29.generated.ts", "VAULT_V29_POWER")
    problems: list[str] = []

    # labs ------------------------------------------------------------------
    sys.path.insert(0, str(ROOT / "backend"))
    from app.game_data import lab_names
    lab_ci = {norm(n): n for n in lab_names()}
    labs = []
    for i, name in enumerate(assets["labResearch"]["researchNames"]):
        name = (name or "").strip()
        if not name:
            labs.append(None)
            continue
        name = LAB_ALIASES.get(name, name)
        labs.append(lab_ci.get(norm(name), name))
    missing = sorted(set(lab_names()) - set(labs))
    if missing:
        problems.append(f"labs of DVT_Laboratory not in the export: {missing}")

    # workshop / WS+ --------------------------------------------------------
    w = assets["workshop"]
    workshop = {cat: [WS_ALIASES.get(n, n) if n else None for n in w[key]]
                for cat, key in (("attack", "upgradeName"), ("defense", "upgradeDefenseName"),
                                 ("utility", "upgradeUtilityName"))}

    def wsp_name(n):
        if not n:
            return None
        n = WSP_ALIASES.get(n, n)
        return n[:-2] if n.endswith(" +") else n
    workshop_plus = {cat: [wsp_name(n) for n in w[key]]
                     for cat, key in (("attack", "enhancementName"), ("defense", "enhancementDefenseName"),
                                      ("utility", "enhancementUtilityName"))}

    # UWs: our stat names in the game's order -------------------------------
    groups = ours("sources/uws/uw_upgrades.json")["groups"]
    game_stats = assets["ultimateWeapons"]["ultimateWeaponUpgradeNames"]
    uws = []
    for slot, uw in enumerate(UW_ORDER):
        stats = list(groups[uw])
        plus = list(groups[uw + " +"])[0]
        if slot * 3 + 2 < len(game_stats):      # check the order against the game
            g = game_stats[slot * 3: slot * 3 + 3]
            for a, b in zip(g, stats):
                if a != b and not (a == "Bonus" and b == "Multiplier"):
                    problems.append(f"UW {uw}: game stat {a!r} vs {b!r}")
        uws.append({"name": uw, "stats": stats, "plus": plus})

    # cards -----------------------------------------------------------------
    card_names = {c["card"] for c in ours("sources/cards/cards.json")["cards"]}
    cards = []
    for n in assets["cards"]["cardNames"]:
        n = (n or "").strip()
        cards.append(n or None)
        if n and n not in card_names:
            problems.append(f"card {n!r} not in cards.json")

    # bots: display stat order of bot_upgrades.json -------------------------
    bgroups = ours("sources/bots/bot_upgrades.json")["groups"]
    bots = []
    for n, key in zip(assets["bots"]["botName"], ("FlameBotPresets", "ThunderBotPresets",
                                                    "GoldenBotPresets", "AmplifyBotPresets",
                                                    "BotBotPresets")):
        st = list(bgroups[n])
        bots.append({"name": n, "presets_key": key, "stats": st[:4], "plus": st[4] if len(st) > 4 else None})

    # guardian chips (guardianChipLevel = 3 stats per slot) -----------------
    gnames = ours("sources/guardians/guardian_upgrades.json")["groups"]
    benefit = assets["guardians"]["chipBenefitNames"]
    guardians = []
    for row in sorted(chips, key=lambda r: r["slotIndex"]):
        s = row["slotIndex"]
        name = row["label"]
        stats = benefit[s * 3: s * 3 + 3]
        if name in gnames and list(gnames[name]) != stats:
            problems.append(f"guardian {name}: {stats} vs {list(gnames[name])}")
        guardians.append({"name": name, "stats": stats, "in_paths": name in gnames})

    # relics: bonus type and value; names matched to relics.json loosely, the
    # game's benefitType -> relics.json bonus type learned from the matches ----
    rel = assets["relics"]
    rows = {norm(r["relic"]): r for r in ours("sources/themes_songs_relics/relics.json")["rows"]}
    votes: dict = {}
    for i, n in enumerate(rel["relicName"]):
        r = rows.get(norm(n or ""))
        if r and i < len(rel["benefitType"]):
            votes.setdefault(rel["benefitType"][i], {}).setdefault(r["bonus_type"], 0)
            votes[rel["benefitType"][i]][r["bonus_type"]] += 1
    type_map = {t: max(v, key=v.get) for t, v in votes.items()}
    relics = []
    for i, n in enumerate(rel["relicName"]):
        r = rows.get(norm(n or ""))
        bt = rel["benefitType"][i] if i < len(rel["benefitType"]) else None
        val = rel["benefit"][i] if i < len(rel["benefit"]) else None
        if r:
            relics.append({"name": r["relic"], "bonus_type": r["bonus_type"], "value": r["value"]})
        elif bt in type_map and val is not None:
            relics.append({"name": n, "bonus_type": type_map[bt], "value": round(val, 6)})
        else:
            relics.append({"name": n, "bonus_type": None, "value": None})
            problems.append(f"relic {i} {n!r}: bonus type unknown")

    # modules ---------------------------------------------------------------
    cat_key = {"Cannon": "cannon", "Armor": "armor", "Generator": "generator", "Core": "core"}
    module_info = {str(r["infoIndex"]): {"name": r["name"], "slot": cat_key.get(r["category"]),
                                         "unique": bool(r["unique"])} for r in info}
    label = {c["clusterValue"]: SUBSTAT_ALIASES.get(c["label"], c["label"]) for c in clusters}
    rarity = {r["value"]: r["name"] for r in eff_rar}
    effects = {}
    for k, row in assets["moduleEffects"]["effects"].items():
        effects[k] = {"name": label.get(row["clusterIndex"]), "rarity": rarity.get(row["rarity"]),
                      "value": row["benefit"]}

    # vault v29 -------------------------------------------------------------
    vault = {}
    for tree, t in (("HARMONY", v_harmony), ("POWER", v_power)):
        for u in t["upgrades"]:
            if "vaultId" in u:
                vault[str(u["vaultId"])] = {"name": u["name"], "tree": tree, "max_level": len(u["levelCosts"]) or 1}

    # themes: coin bonus per owned item (Themes & Songs sheet) --------------
    ts = ours("sources/themes_songs_relics/themes_songs.json")["bonus_per_item"]

    return {
        "name": "Позиции официального JSON-экспорта игры (tool_export.json) -> имена приложения",
        "source": {"sdk": "https://github.com/TmRxJD/TheTowerSDK (MIT, Copyright (c) 2026 TmRxJD)",
                   "catalog_revision": meta.get("catalogRevision"),
                   "tool": "tools/extract_export_catalog.py"},
        "labs": labs,
        "workshop": workshop,
        "workshop_plus": workshop_plus,
        "uws": uws,
        "cards": cards,
        "bots": bots,
        "bot_save_order": "save Levels = [secondary, range, cooldown, primary]; display = [primary, cooldown, secondary, range]",
        "guardians": guardians,
        "relics": relics,
        "module_slots": ["cannon", "armor", "generator", "core"],
        "module_rarities": MODULE_RARITIES,
        "module_info": module_info,
        "module_effects": effects,
        "vault": vault,
        "themes_bonus_per_item": {
            "TowerUnlocked": ts["tower_skin"], "BackgroundUnlocked": ts["background"],
            "TrackAvailable": ts["song"], "GuardianSkinUnlocked": ts["guardian_skin"],
            "ProfileBannerUnlocked": ts["banner"]},
        "problems": problems,
    }


def main():
    if len(sys.argv) < 2:
        raise SystemExit(__doc__)
    sdk = Path(sys.argv[1])
    out = Path(sys.argv[2]) if len(sys.argv) > 2 else DATA / "sources/game_export/export_catalog.json"
    cat = build(sdk)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(cat, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"wrote {out}")
    for p in cat["problems"]:
        print("  !", p)


if __name__ == "__main__":
    main()
