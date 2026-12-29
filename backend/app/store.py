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

from .parts import split

SCHEMA = [
    """CREATE TABLE IF NOT EXISTS players (
        id TEXT PRIMARY KEY,
        player TEXT NOT NULL,          -- PlayerState JSON (incl. settings)
        filename TEXT,
        raw TEXT,                      -- the uploaded file, zlib+base64 (re-parsed after parser changes)
        created_at INTEGER NOT NULL,
        updated_at INTEGER NOT NULL
    )""",
    """CREATE TABLE IF NOT EXISTS results (
        id TEXT PRIMARY KEY REFERENCES players(id),
        result TEXT NOT NULL,          -- zlib+base64 JSON: the meta part of compute_all() (parts.py)
        version INTEGER,               -- its RESULT_VERSION
        computed_at INTEGER NOT NULL
    )""",
    # the result's big parts (a path variant, a profile page), fetched one at a time (parts.py)
    """CREATE TABLE IF NOT EXISTS result_parts (
        id TEXT NOT NULL,
        key TEXT NOT NULL,
        data TEXT NOT NULL,            -- zlib+base64 JSON
        PRIMARY KEY (id, key)
    )""",
    # accounts: passkey login, one import (player) per account
    """CREATE TABLE IF NOT EXISTS users (
        id TEXT PRIMARY KEY,
        player_id TEXT,
        created_at INTEGER NOT NULL
    )""",
    """CREATE TABLE IF NOT EXISTS credentials (
        id TEXT PRIMARY KEY,           -- base64url credential id
        user_id TEXT NOT NULL,
        pubkey TEXT NOT NULL,          -- JSON {alg, x, y} or {alg, n, e}
        sign_count INTEGER NOT NULL,
        created_at INTEGER NOT NULL
    )""",
    """CREATE TABLE IF NOT EXISTS sessions (
        token TEXT PRIMARY KEY,
        user_id TEXT NOT NULL,
        expires INTEGER NOT NULL
    )""",
    """CREATE TABLE IF NOT EXISTS challenges (
        challenge TEXT PRIMARY KEY,
        kind TEXT NOT NULL,
        data TEXT,
        expires INTEGER NOT NULL
    )""",
]


def pack(obj) -> str:
    return base64.b64encode(zlib.compress(json.dumps(obj, ensure_ascii=False).encode(), 6)).decode()


def pack_bytes(b: bytes) -> str:
    return base64.b64encode(zlib.compress(b, 6)).decode()


def unpack_bytes(s: str) -> bytes:
    return zlib.decompress(base64.b64decode(s))


def unpack(s: str):
    return json.loads(zlib.decompress(base64.b64decode(s)).decode())


class FileStore:
    def __init__(self, root: Path):
        self.root = root
        root.mkdir(parents=True, exist_ok=True)

    async def save(self, pid: str, player: dict, result: dict, filename: str | None = None,
                   raw: bytes | None = None):
        f = self.root / f"{pid}.json"
        old = json.loads(f.read_text()) if f.is_file() else {}
        meta, parts = split(result)
        f.write_text(json.dumps(
            {"id": pid, "player": player, "filename": filename or old.get("filename"),
             "raw": pack_bytes(raw) if raw is not None else old.get("raw"), "result": pack(meta),
             "parts": {k: pack(v) for k, v in parts.items()}},
            ensure_ascii=False))

    async def load_part(self, pid: str, key: str):
        f = self.root / f"{pid}.json"
        if not pid.isalnum() or not f.is_file():
            return None
        d = (json.loads(f.read_text()).get("parts") or {}).get(key)
        return unpack(d) if d else None

    async def load_raw(self, pid: str):
        f = self.root / f"{pid}.json"
        if not pid.isalnum() or not f.is_file():
            return None
        d = json.loads(f.read_text())
        return (d.get("filename") or "", unpack_bytes(d["raw"])) if d.get("raw") else None

    async def load(self, pid: str):
        f = self.root / f"{pid}.json"
        if not pid.isalnum() or not f.is_file():
            return None
        d = json.loads(f.read_text())
        return d["player"], unpack(d["result"])


    async def delete(self, pid: str):
        f = self.root / f"{pid}.json"
        if pid.isalnum() and f.is_file():
            f.unlink()

    # --- accounts (one JSON file; local development only)
    def _auth(self) -> dict:
        f = self.root / "_auth.json"
        d = json.loads(f.read_text()) if f.is_file() else {}
        for k in ("users", "credentials", "sessions", "challenges"):
            d.setdefault(k, {})
        return d

    def _auth_save(self, d: dict):
        (self.root / "_auth.json").write_text(json.dumps(d))

    async def put_challenge(self, challenge: str, kind: str, data: str, expires: int):
        d = self._auth(); d["challenges"][challenge] = {"kind": kind, "data": data, "expires": expires}; self._auth_save(d)

    async def take_challenge(self, challenge: str, kind: str):
        d = self._auth(); c = d["challenges"].pop(challenge, None); self._auth_save(d)
        return c["data"] if c and c["kind"] == kind and c["expires"] >= int(time.time()) else None

    async def create_user(self, uid: str):
        d = self._auth(); d["users"][uid] = {"player_id": None, "created_at": int(time.time())}; self._auth_save(d)

    async def get_user(self, uid: str):
        u = self._auth()["users"].get(uid)
        return {"id": uid, **u} if u else None

    async def set_user_player(self, uid: str, pid: str | None):
        d = self._auth(); d["users"][uid]["player_id"] = pid; self._auth_save(d)

    async def add_credential(self, cid: str, uid: str, key: dict, count: int):
        d = self._auth(); d["credentials"][cid] = {"user_id": uid, "pubkey": key, "sign_count": count}; self._auth_save(d)

    async def get_credential(self, cid: str):
        c = self._auth()["credentials"].get(cid)
        return {"id": cid, **c} if c else None

    async def set_sign_count(self, cid: str, count: int):
        d = self._auth(); d["credentials"][cid]["sign_count"] = count; self._auth_save(d)

    async def create_session(self, token: str, uid: str, expires: int):
        d = self._auth(); d["sessions"][token] = {"user_id": uid, "expires": expires}; self._auth_save(d)

    async def get_session_user(self, token: str):
        s = self._auth()["sessions"].get(token)
        return s["user_id"] if s and s["expires"] >= int(time.time()) else None

    async def delete_session(self, token: str):
        d = self._auth(); d["sessions"].pop(token, None); self._auth_save(d)


class D1Store:
    _ready = False

    def __init__(self, db):
        self.db = db

    async def _init(self):
        if not D1Store._ready:
            for sql in SCHEMA:
                await self.db.prepare(sql).run()
            for alter in ("ALTER TABLE players ADD COLUMN raw TEXT",       # tables made before these columns
                          "ALTER TABLE results ADD COLUMN version INTEGER"):
                try:
                    await self.db.prepare(alter).run()
                except Exception:
                    pass
            D1Store._ready = True

    async def save(self, pid: str, player: dict, result: dict, filename: str | None = None,
                   raw: bytes | None = None):
        await self._init()
        now = int(time.time())
        await self.db.prepare(
            "INSERT INTO players (id, player, filename, raw, created_at, updated_at) VALUES (?, ?, ?, ?, ?, ?) "
            "ON CONFLICT(id) DO UPDATE SET player = excluded.player, updated_at = excluded.updated_at, "
            "raw = COALESCE(NULLIF(excluded.raw, ''), players.raw)"
        ).bind(pid, json.dumps(player, ensure_ascii=False), filename or "",
               pack_bytes(raw) if raw is not None else "", now, now).run()
        meta, parts = split(result)
        await self.db.prepare("DELETE FROM result_parts WHERE id = ?").bind(pid).run()
        stmts = [self.db.prepare("INSERT INTO result_parts (id, key, data) VALUES (?, ?, ?)").bind(pid, k, pack(v))
                 for k, v in parts.items()]
        for i in range(0, len(stmts), 50):                 # D1 batch: one round trip per 50 rows
            await self._batch(stmts[i:i + 50])
        await self.db.prepare(
            "INSERT INTO results (id, result, version, computed_at) VALUES (?, ?, ?, ?) "
            "ON CONFLICT(id) DO UPDATE SET result = excluded.result, version = excluded.version, "
            "computed_at = excluded.computed_at"
        ).bind(pid, pack(meta), result.get("version"), now).run()

    async def _batch(self, stmts):
        try:
            await self.db.batch(stmts)        # the workers binding takes a Python list
        except Exception:                     # a batch is all-or-nothing: run them one by one
            for st in stmts:
                await st.run()

    async def load_part(self, pid: str, key: str):
        row = await self._first("SELECT data FROM result_parts WHERE id = ? AND key = ?", pid, key)
        return unpack(row["data"]) if row else None

    async def load(self, pid: str):
        await self._init()
        row = await self.db.prepare(
            "SELECT p.player AS player, r.result AS result FROM players p JOIN results r ON r.id = p.id WHERE p.id = ?"
        ).bind(pid).first()
        if row is None or not hasattr(row, "player"):
            return None
        return json.loads(row.player), unpack(row.result)

    async def delete(self, pid: str):
        await self._init()
        await self.db.prepare("DELETE FROM result_parts WHERE id = ?").bind(pid).run()
        await self.db.prepare("DELETE FROM results WHERE id = ?").bind(pid).run()
        await self.db.prepare("DELETE FROM players WHERE id = ?").bind(pid).run()

    # --- accounts
    async def _first(self, sql: str, *args):
        await self._init()
        row = await self.db.prepare(sql).bind(*args).first()
        if row is None:
            return None
        try:
            return row.to_py()
        except AttributeError:
            return row if isinstance(row, dict) else {k: getattr(row, k) for k in dir(row) if not k.startswith("_")}

    async def _run(self, sql: str, *args):
        await self._init()
        await self.db.prepare(sql).bind(*args).run()

    async def put_challenge(self, challenge: str, kind: str, data: str, expires: int):
        await self._run("DELETE FROM challenges WHERE expires < ?", int(time.time()))
        await self._run("INSERT INTO challenges (challenge, kind, data, expires) VALUES (?, ?, ?, ?)",
                        challenge, kind, data or "", expires)

    async def take_challenge(self, challenge: str, kind: str):
        row = await self._first("SELECT kind, data, expires FROM challenges WHERE challenge = ?", challenge)
        await self._run("DELETE FROM challenges WHERE challenge = ?", challenge)
        if not row or row["kind"] != kind or int(row["expires"]) < int(time.time()):
            return None
        return row["data"]

    async def create_user(self, uid: str):
        await self._run("INSERT INTO users (id, player_id, created_at) VALUES (?, NULL, ?)", uid, int(time.time()))

    async def get_user(self, uid: str):
        return await self._first("SELECT id, player_id, created_at FROM users WHERE id = ?", uid)

    async def set_user_player(self, uid: str, pid: str | None):
        await self._run("UPDATE users SET player_id = ? WHERE id = ?", pid, uid)

    async def add_credential(self, cid: str, uid: str, key: dict, count: int):
        await self._run("INSERT INTO credentials (id, user_id, pubkey, sign_count, created_at) VALUES (?, ?, ?, ?, ?)",
                        cid, uid, json.dumps(key), count, int(time.time()))

    async def get_credential(self, cid: str):
        row = await self._first("SELECT id, user_id, pubkey, sign_count FROM credentials WHERE id = ?", cid)
        if row:
            row["pubkey"] = json.loads(row["pubkey"])
        return row

    async def set_sign_count(self, cid: str, count: int):
        await self._run("UPDATE credentials SET sign_count = ? WHERE id = ?", count, cid)

    async def create_session(self, token: str, uid: str, expires: int):
        await self._run("DELETE FROM sessions WHERE expires < ?", int(time.time()))
        await self._run("INSERT INTO sessions (token, user_id, expires) VALUES (?, ?, ?)", token, uid, expires)

    async def get_session_user(self, token: str):
        row = await self._first("SELECT user_id, expires FROM sessions WHERE token = ?", token)
        return row["user_id"] if row and int(row["expires"]) >= int(time.time()) else None

    async def delete_session(self, token: str):
        await self._run("DELETE FROM sessions WHERE token = ?", token)

    async def load_raw(self, pid: str):
        row = await self._first("SELECT filename, raw FROM players WHERE id = ?", pid)
        return (row.get("filename") or "", unpack_bytes(row["raw"])) if row and row.get("raw") else None
