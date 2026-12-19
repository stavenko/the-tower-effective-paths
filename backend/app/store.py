"""Storage of uploaded players and their precomputed results.

- D1Store: Cloudflare D1 (SQL) inside the Worker.
- FileStore: local files under var/ for development without Cloudflare.

Results are stored zlib-compressed + base64 (they can exceed D1's row limit
uncompressed when a path has many steps).
"""
from __future__ import annotations

import base64
import json
import time
import zlib
from pathlib import Path

SCHEMA = [
    """CREATE TABLE IF NOT EXISTS players (
        id TEXT PRIMARY KEY,
        player TEXT NOT NULL,          -- PlayerState JSON (incl. settings)
        filename TEXT,
        created_at INTEGER NOT NULL,
        updated_at INTEGER NOT NULL
    )""",
    """CREATE TABLE IF NOT EXISTS results (
        id TEXT PRIMARY KEY REFERENCES players(id),
        result TEXT NOT NULL,          -- zlib+base64 JSON of compute_all()
        computed_at INTEGER NOT NULL
    )""",
]


def pack(obj) -> str:
    return base64.b64encode(zlib.compress(json.dumps(obj, ensure_ascii=False).encode(), 6)).decode()


def unpack(s: str):
    return json.loads(zlib.decompress(base64.b64decode(s)).decode())


class FileStore:
    def __init__(self, root: Path):
        self.root = root
        root.mkdir(parents=True, exist_ok=True)

    async def save(self, pid: str, player: dict, result: dict, filename: str | None = None):
        (self.root / f"{pid}.json").write_text(json.dumps(
            {"id": pid, "player": player, "filename": filename, "result": pack(result)}, ensure_ascii=False))

    async def load(self, pid: str):
        f = self.root / f"{pid}.json"
        if not pid.isalnum() or not f.is_file():
            return None
        d = json.loads(f.read_text())
        return d["player"], unpack(d["result"])


class D1Store:
    _ready = False

    def __init__(self, db):
        self.db = db

    async def _init(self):
        if not D1Store._ready:
            for sql in SCHEMA:
                await self.db.prepare(sql).run()
            D1Store._ready = True

    async def save(self, pid: str, player: dict, result: dict, filename: str | None = None):
        await self._init()
        now = int(time.time())
        await self.db.prepare(
            "INSERT INTO players (id, player, filename, created_at, updated_at) VALUES (?, ?, ?, ?, ?) "
            "ON CONFLICT(id) DO UPDATE SET player = excluded.player, updated_at = excluded.updated_at"
        ).bind(pid, json.dumps(player, ensure_ascii=False), filename or "", now, now).run()
        await self.db.prepare(
            "INSERT INTO results (id, result, computed_at) VALUES (?, ?, ?) "
            "ON CONFLICT(id) DO UPDATE SET result = excluded.result, computed_at = excluded.computed_at"
        ).bind(pid, pack(result), now).run()

    async def load(self, pid: str):
        await self._init()
        row = await self.db.prepare(
            "SELECT p.player AS player, r.result AS result FROM players p JOIN results r ON r.id = p.id WHERE p.id = ?"
        ).bind(pid).first()
        if row is None or not hasattr(row, "player"):
            return None
        return json.loads(row.player), unpack(row.result)
