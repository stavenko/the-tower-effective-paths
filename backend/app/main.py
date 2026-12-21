"""HTTP API + static frontend (same app runs locally and in the Cloudflare Worker).

POST /api/players                 raw file body (header X-Filename) -> all paths precomputed
GET  /api/players/{id}            stored result
POST /api/players/{id}/settings   change settings (CpH, lab speed, mode, steps) -> recompute
"""
from __future__ import annotations

import hashlib
from pathlib import Path

from fastapi import FastAPI, HTTPException, Request
from pydantic import BaseModel

from .compute import RESULT_VERSION, compute_all
from .parsers import ParseError, parse_player_file
from .player import PlayerState, Settings
from .store import D1Store, FileStore

ROOT = Path(__file__).resolve().parents[2]
MAX_UPLOAD = 5 * 1024 * 1024

app = FastAPI(title="The Tower Effective Paths")
_file_store: FileStore | None = None


def get_store(request: Request):
    env = request.scope.get("env")
    db = getattr(env, "DB", None) if env is not None else None
    if db is not None:
        return D1Store(db)
    global _file_store
    if _file_store is None:
        _file_store = FileStore(ROOT / "var" / "players")
    return _file_store


@app.post("/api/players")
async def upload(request: Request):
    data = await request.body()
    if not data:
        raise HTTPException(400, "Пустой файл")
    if len(data) > MAX_UPLOAD:
        raise HTTPException(413, "Файл слишком большой")
    from urllib.parse import unquote
    filename = unquote(request.headers.get("x-filename", ""))
    try:
        player = parse_player_file(filename, data)
    except ParseError as e:
        raise HTTPException(422, str(e))
    pid = hashlib.sha256(data).hexdigest()[:16]
    result = compute_all(player)
    await get_store(request).save(pid, player.to_dict(), result, filename)
    return {"id": pid, **result}


@app.get("/api/players/{pid}")
async def get_player(pid: str, request: Request):
    got = await get_store(request).load(pid) if pid.isalnum() else None
    if not got:
        raise HTTPException(404, "not found")
    player_d, result = got[0], got[1]
    if result.get("version") != RESULT_VERSION:      # stored before a calc change
        player = PlayerState.from_dict(player_d)
        result = compute_all(player)
        await get_store(request).save(pid, player.to_dict(), result)
    return {"id": pid, **result}


class SettingsIn(BaseModel):
    cost_mode: str | None = None
    lab_speedup: float | None = None
    coin_per_hour: float | None = None
    steps: int | None = None
    max_levels_per_upgrade: int | None = None
    extra: dict | None = None        # path inputs (settings.extra), merged


EXTRA_KEYS = {"regen_include_wall", "hp_include_wall"}   # editable from the page


@app.post("/api/players/{pid}/settings")
async def update_settings(pid: str, s: SettingsIn, request: Request):
    store = get_store(request)
    got = await store.load(pid) if pid.isalnum() else None
    if not got:
        raise HTTPException(404, "not found")
    player = PlayerState.from_dict(got[0])
    cur = player.settings.__dict__.copy()
    extra = dict(cur.get("extra") or {})
    extra.update({k: v for k, v in (s.extra or {}).items() if k in EXTRA_KEYS})
    cur.update({k: v for k, v in s.model_dump().items() if v is not None and k != "extra"})
    cur["extra"] = extra
    cur["steps"] = max(1, min(int(cur["steps"]), 300))
    if cur.get("max_levels_per_upgrade") is not None and cur["max_levels_per_upgrade"] <= 0:
        cur["max_levels_per_upgrade"] = None
    player.settings = Settings(**cur)
    result = compute_all(player)
    await store.save(pid, player.to_dict(), result)
    return {"id": pid, **result}


def mount_frontend(application: FastAPI):
    """Local dev only: in the Worker the frontend is served as static assets."""
    from fastapi.staticfiles import StaticFiles
    application.mount("/", StaticFiles(directory=ROOT / "frontend", html=True), name="frontend")
