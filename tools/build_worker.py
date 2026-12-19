"""Prepare worker/src for the Cloudflare Python Worker.

Python Workers bundle only .py files, so:
- backend/app is copied to worker/src/app;
- every data/**/*.json is embedded as a module of worker/src/gamedata
  (app/datafiles.py loads them from there).
Generated folders are git-ignored. Run before `pywrangler dev/deploy`.
"""
import json
import re
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "worker" / "src"


def main():
    app_dst = SRC / "app"
    shutil.rmtree(app_dst, ignore_errors=True)
    shutil.copytree(ROOT / "backend" / "app", app_dst,
                    ignore=shutil.ignore_patterns("__pycache__", "*.pyc", "local.py"))

    gd = SRC / "gamedata"
    shutil.rmtree(gd, ignore_errors=True)
    gd.mkdir(parents=True)
    index = {}
    for f in sorted((ROOT / "data").rglob("*.json")):
        rel = f.relative_to(ROOT / "data").as_posix()
        mod = "m_" + re.sub(r"[^0-9a-zA-Z]+", "_", rel[:-5]).lower()
        text = json.dumps(json.loads(f.read_text()), ensure_ascii=False, separators=(",", ":"))
        (gd / f"{mod}.py").write_text("DATA = " + repr(text) + "\n")
        index[rel] = mod
    (gd / "__init__.py").write_text("FILES = " + repr(index) + "\n")
    size = sum(p.stat().st_size for p in SRC.rglob("*.py"))
    print(f"worker/src ready: {len(index)} data files, {size / 1e6:.1f} MB of .py")


if __name__ == "__main__":
    main()
