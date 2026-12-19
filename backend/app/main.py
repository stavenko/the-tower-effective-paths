"""HTTP API + static frontend.

POST /api/players            upload a player file -> all paths precomputed
GET  /api/players/{id}       cached result
POST /api/players/{id}/settings  change settings (CpH, lab speed, mode, steps) -> recompute
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

from fastapi import FastAPI, File, HTTPException, UploadFile
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

from .compute import compute_all
from .parsers import ParseError, parse_player_file
from .player import PlayerState, Settings

ROOT = Path(__file__).resolve().parents[2]
STORE = ROOT / "var" / "players"
STORE.mkdir(parents=True, exist_ok=True)
FRONTEND = ROOT / "frontend"

app = FastAPI(title="The Tower Effective Paths")
_cache: dict[str, dict] = {}


def _save(pid: str, player: PlayerState, result: dict) -> dict:
    payload = {"id": pid, "player": player.to_dict(), "result": result}
    (STORE / f"{pid}.json").write_text(json.dumps(payload, ensure_ascii=False))
    _cache[pid] = payload
    return payload


def _load(pid: str) -> dict:
    if pid in _cache:
        return _cache[pid]
    f = STORE / f"{pid}.json"
    if not f.is_file() or not pid.isalnum():
        raise HTTPException(404, "not found")
    _cache[pid] = json.loads(f.read_text())
    return _cache[pid]


def _public(payload: dict) -> dict:
    return {"id": payload["id"], **payload["result"]}


@app.post("/api/players")
async def upload(file: UploadFile = File(...)):
    data = await file.read()
    pid = hashlib.sha256(data).hexdigest()[:16]
    try:
        player = parse_player_file(file.filename or "", data)
    except ParseError as e:
        raise HTTPException(422, str(e))
    return _public(_save(pid, player, compute_all(player)))


@app.get("/api/players/{pid}")
def get_player(pid: str):
    return _public(_load(pid))


class SettingsIn(BaseModel):
    cost_mode: str | None = None
    lab_speedup: float | None = None
    coin_per_hour: float | None = None
    steps: int | None = None
    max_levels_per_upgrade: int | None = None


@app.post("/api/players/{pid}/settings")
def update_settings(pid: str, s: SettingsIn):
    payload = _load(pid)
    player = PlayerState.from_dict(payload["player"])
    cur = player.settings.__dict__.copy()
    cur.update({k: v for k, v in s.model_dump().items() if v is not None})
    cur["steps"] = max(1, min(int(cur["steps"]), 300))
    if s.max_levels_per_upgrade is not None and s.max_levels_per_upgrade <= 0:
        cur["max_levels_per_upgrade"] = None
    player.settings = Settings(**cur)
    return _public(_save(pid, player, compute_all(player)))


@app.get("/")
def index():
    return FileResponse(FRONTEND / "index.html")


app.mount("/static", StaticFiles(directory=FRONTEND), name="static")
