"""The stored result in parts: the page gets the small «meta» part (menu, profile,
calculators, sync, an index of path variants) and fetches one path variant or one
profile page when it is opened. Computed once at upload, split here for storage."""
from __future__ import annotations

PATH_FIELDS = ("id", "tab", "title", "unit", "description", "objective_label", "variant", "error")


def path_key(p: dict) -> str:
    v = p.get("variant") or {}
    return "p:" + p["id"] + "|" + "&".join(f"{k}={v[k]}" for k in sorted(v))


def split(result: dict) -> tuple[dict, dict]:
    meta = {k: v for k, v in result.items() if k not in ("paths", "profile_by")}
    parts = {}
    index = []
    for p in result.get("paths", []):
        k = path_key(p)
        parts[k] = p
        index.append({**{f: p[f] for f in PATH_FIELDS if f in p}, "key": k})
    meta["paths"] = index
    for i, pr in (result.get("profile_by") or {}).items():
        parts[f"profile:{i}"] = pr
    meta["profile_keys"] = sorted(result.get("profile_by") or {})
    return meta, parts
