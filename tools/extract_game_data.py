"""Extract game data tables (DVT_* sheets etc.) from an xlsx export of the
Effective Paths spreadsheet into JSON grids under data/game/.

Usage: python tools/extract_game_data.py path/to/export.xlsx [out_dir]

Each sheet becomes <name>.json: {"sheet": name, "rows": [[cell, ...], ...]}
Row/column indexes are 0-based (A1 -> rows[0][0]). Durations are seconds,
errors are strings like "#VALUE!". Use backend/app/game_data.py to read ranges
in A1 notation.
"""
import datetime as dt
import json
import sys
import warnings
from pathlib import Path

import openpyxl

SHEETS = [
    "DVT_Laboratory", "DVT_Laboratory_Unlock", "DVT_Workshop", "WSValues",
    "DVT_Modules", "DVT_UWs", "DVT_VAULT", "DVT_Bot", "DVT_Guardians",
    "EP_HELPER",
]


def conv(v):
    if isinstance(v, dt.timedelta):
        return v.total_seconds()
    if isinstance(v, dt.time):
        return v.hour * 3600 + v.minute * 60 + v.second + v.microsecond / 1e6
    if isinstance(v, (dt.datetime, dt.date)):
        # Google exports durations > 1 day sometimes as dates from 1899-12-30
        base = dt.datetime(1899, 12, 30)
        if isinstance(v, dt.date) and not isinstance(v, dt.datetime):
            v = dt.datetime(v.year, v.month, v.day)
        return (v - base).total_seconds()
    return v


def main():
    src = Path(sys.argv[1])
    out = Path(sys.argv[2]) if len(sys.argv) > 2 else Path(__file__).resolve().parents[1] / "data" / "game"
    out.mkdir(parents=True, exist_ok=True)
    warnings.simplefilter("ignore")
    wb = openpyxl.load_workbook(src, data_only=True, read_only=True)
    for name in SHEETS:
        ws = wb[name]
        rows = [[conv(v) for v in r] for r in ws.iter_rows(values_only=True)]
        # trim trailing empty rows / cols
        while rows and all(v in (None, "") for v in rows[-1]):
            rows.pop()
        width = max((max((i + 1 for i, v in enumerate(r) if v not in (None, "")), default=0) for r in rows), default=0)
        rows = [r[:width] for r in rows]
        (out / f"{name}.json").write_text(json.dumps({"sheet": name, "rows": rows}, ensure_ascii=False))
        print(f"{name}: {len(rows)} rows x {width} cols")


if __name__ == "__main__":
    main()
