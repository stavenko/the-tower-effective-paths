"""Read-only access to game data tables extracted from the spreadsheet.

Tables live in data/game/<Sheet>.json as 0-based grids. Use `rng` with A1
notation exactly as in the original sheet formulas, e.g.
    rng("DVT_UWs!G3:G49")  -> list of values (column)
    rng("DVT_Modules!A3:E17") -> list of rows
"""
from __future__ import annotations

import json
import re
from functools import lru_cache
from pathlib import Path

DATA_DIR = Path(__file__).resolve().parents[2] / "data" / "game"

_A1 = re.compile(r"^\$?([A-Z]+)\$?(\d+)$")


def col_index(letters: str) -> int:
    n = 0
    for ch in letters:
        n = n * 26 + (ord(ch) - 64)
    return n - 1


def parse_cell(ref: str) -> tuple[int, int]:
    m = _A1.match(ref)
    if not m:
        raise ValueError(f"bad cell ref {ref!r}")
    return int(m.group(2)) - 1, col_index(m.group(1))


@lru_cache(maxsize=None)
def sheet(name: str) -> list[list]:
    from .datafiles import load_json
    return load_json(f"game/{name}.json")["rows"]


def cell(sheet_name: str, ref: str):
    r, c = parse_cell(ref)
    rows = sheet(sheet_name)
    if r >= len(rows) or c >= len(rows[r]):
        return None
    return rows[r][c]


def rng(a1: str):
    """Return a 1-D list for single row/column ranges, else a list of rows."""
    sheet_name, ref = a1.replace("'", "").split("!")
    a, b = ref.split(":")
    r1, c1 = parse_cell(a)
    r2, c2 = parse_cell(b)
    rows = sheet(sheet_name)
    out = []
    for r in range(r1, r2 + 1):
        row = rows[r] if r < len(rows) else []
        out.append([row[c] if c < len(row) else None for c in range(c1, c2 + 1)])
    if c1 == c2:
        return [x[0] for x in out]
    if r1 == r2:
        return out[0]
    return out


def num(v, default: float = 0.0) -> float:
    if isinstance(v, (int, float)) and not isinstance(v, bool):
        return float(v)
    return default


# ---------------------------------------------------------------- labs

@lru_cache(maxsize=None)
def _lab_columns() -> dict[str, int]:
    header = sheet("DVT_Laboratory")[0]
    return {str(v).strip(): i for i, v in enumerate(header) if i > 0 and v not in (None, "")}


def lab_names() -> list[str]:
    return list(_lab_columns())


def lab_row(level: int) -> list | None:
    """Row of DVT_Laboratory for lab level `level` (1-based, row 3 = level 1)."""
    rows = sheet("DVT_Laboratory")
    idx = level + 1
    return rows[idx] if 0 <= idx - 2 and idx < len(rows) else None


def lab_duration(name: str, level: int) -> float | None:
    """Base duration (seconds) to research level `level` of lab `name`."""
    c = _lab_columns()[name]
    row = lab_row(level)
    return num(row[c], None) if row and c < len(row) else None


def lab_cost(name: str, level: int) -> float | None:
    """Base coin cost to research level `level` of lab `name`."""
    c = _lab_columns()[name] + 1
    row = lab_row(level)
    return num(row[c], None) if row and c < len(row) else None


@lru_cache(maxsize=None)
def lab_max_level(name: str) -> int:
    c = _lab_columns()[name]
    rows = sheet("DVT_Laboratory")
    lvl = 0
    for r in range(2, len(rows)):
        row = rows[r]
        if c < len(row) and isinstance(row[c], (int, float)):
            lvl = r - 1
    return lvl
