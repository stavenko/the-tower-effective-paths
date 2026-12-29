"""HTTP API + static frontend (same app runs locally and in the Cloudflare Worker).

POST /api/players                 raw file body (header X-Filename) -> all paths precomputed
GET  /api/players/{id}            stored result
POST /api/players/{id}/settings   change settings (CpH, lab speed, mode, steps) -> recompute
POST /api/auth/...                passkey sign-up / sign-in (app/webauthn.py); one import per account
"""
from __future__ import annotations

import hashlib
import secrets
import time
from pathlib import Path

from fastapi import FastAPI, HTTPException, Request, Response
from pydantic import BaseModel

from . import webauthn as wa

from .compute import RESULT_VERSION, compute_all
from .parsers import ParseError, parse_player_file
from .player import PlayerState, Settings
from .parts import split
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


# ------------------------------------------------------------------ accounts

SESSION_COOKIE = "sid"
SESSION_DAYS = 90
RP_NAME = "Tower Effective Paths"


def _rp(request: Request) -> tuple[str, str]:
    """(rp id, expected origin) of the site the request came to."""
    host = request.url.hostname or "localhost"
    return host, f"{request.url.scheme}://{request.url.netloc}"


async def current_user(request: Request) -> dict | None:
    token = request.cookies.get(SESSION_COOKIE)
    if not token:
        return None
    store = get_store(request)
    uid = await store.get_session_user(token)
    return await store.get_user(uid) if uid else None


async def require_user(request: Request) -> dict:
    u = await current_user(request)
    if not u:
        raise HTTPException(401, "Войдите по пасскею")
    return u


async def _start_session(request: Request, response: Response, uid: str):
    token = secrets.token_urlsafe(32)
    await get_store(request).create_session(token, uid, int(time.time()) + SESSION_DAYS * 86400)
    response.set_cookie(SESSION_COOKIE, token, max_age=SESSION_DAYS * 86400, httponly=True,
                        secure=request.url.scheme == "https", samesite="lax", path="/")


@app.get("/api/auth/me")
async def me(request: Request):
    u = await current_user(request)
    return {"user": {"id": u["id"]} if u else None, "player_id": (u or {}).get("player_id"),
            "version": RESULT_VERSION}


@app.post("/api/auth/register/begin")
async def register_begin(request: Request):
    rp_id, _ = _rp(request)
    challenge = wa.b64url(secrets.token_bytes(32))
    uid = wa.b64url(secrets.token_bytes(16))
    await get_store(request).put_challenge(challenge, "create", uid, int(time.time()) + 300)
    name = "Игрок " + uid[:6]
    return {"publicKey": {
        "challenge": challenge, "rp": {"id": rp_id, "name": RP_NAME},
        "user": {"id": uid, "name": name, "displayName": name},
        "pubKeyCredParams": [{"type": "public-key", "alg": -7}, {"type": "public-key", "alg": -257}],
        "authenticatorSelection": {"residentKey": "required", "requireResidentKey": True,
                                   "userVerification": "preferred"},
        "attestation": "none", "timeout": 120000,
    }}


@app.post("/api/auth/register/finish")
async def register_finish(request: Request, response: Response):
    body = await request.json()
    rp_id, origin = _rp(request)
    store = get_store(request)
    try:
        challenge = wa.challenge_of(body.get("clientDataJSON", ""))
        uid = await store.take_challenge(challenge, "create")
        if not uid:
            raise wa.WebAuthnError("challenge expired")
        reg = wa.verify_registration(body, challenge, origin, rp_id)
    except (wa.WebAuthnError, KeyError, IndexError, TypeError) as e:
        raise HTTPException(400, f"Пасскей не принят: {e}")
    if await store.get_credential(reg["cred_id"]):
        raise HTTPException(400, "Этот пасскей уже зарегистрирован")
    await store.create_user(uid)
    await store.add_credential(reg["cred_id"], uid, reg["key"], reg["sign_count"])
    await _start_session(request, response, uid)
    return {"user": {"id": uid}, "player_id": None}


@app.post("/api/auth/login/begin")
async def login_begin(request: Request):
    rp_id, _ = _rp(request)
    challenge = wa.b64url(secrets.token_bytes(32))
    await get_store(request).put_challenge(challenge, "get", "", int(time.time()) + 300)
    return {"publicKey": {"challenge": challenge, "rpId": rp_id, "allowCredentials": [],
                          "userVerification": "preferred", "timeout": 120000}}


@app.post("/api/auth/login/finish")
async def login_finish(request: Request, response: Response):
    body = await request.json()
    rp_id, origin = _rp(request)
    store = get_store(request)
    try:
        challenge = wa.challenge_of(body.get("clientDataJSON", ""))
        if await store.take_challenge(challenge, "get") is None:
            raise wa.WebAuthnError("challenge expired")
        cred = await store.get_credential(body.get("id", ""))
        if not cred:
            raise wa.WebAuthnError("unknown passkey")
        count = wa.verify_assertion(body, challenge, origin, rp_id, cred["pubkey"], int(cred["sign_count"]))
    except (wa.WebAuthnError, KeyError, IndexError, TypeError) as e:
        raise HTTPException(400, f"Вход не удался: {e}")
    await store.set_sign_count(cred["id"], count)
    await _start_session(request, response, cred["user_id"])
    u = await store.get_user(cred["user_id"])
    return {"user": {"id": u["id"]}, "player_id": u.get("player_id")}


@app.post("/api/auth/logout")
async def logout(request: Request, response: Response):
    token = request.cookies.get(SESSION_COOKIE)
    if token:
        await get_store(request).delete_session(token)
    response.delete_cookie(SESSION_COOKIE, path="/")
    return {"ok": True}


async def _reparse(request: Request, pid: str, player_d: dict) -> PlayerState:
    """The stored upload parsed again (new parser features), with the player's settings kept;
    the stored PlayerState when the upload predates raw storage."""
    got = await get_store(request).load_raw(pid)
    if got:
        try:
            player = parse_player_file(got[0], got[1])
            player.settings = PlayerState.from_dict(player_d).settings
            return player
        except ParseError:
            pass
    return PlayerState.from_dict(player_d)


async def _own_player(request: Request, pid: str) -> dict:
    u = await require_user(request)
    if not pid.isalnum() or u.get("player_id") != pid:
        raise HTTPException(404, "not found")
    return u


# ------------------------------------------------------------------ players

@app.post("/api/players")
async def upload(request: Request):
    user = await require_user(request)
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
    store = get_store(request)
    await store.save(pid, player.to_dict(), result, filename, raw=data)
    result = split(result)[0]
    old = user.get("player_id")
    await store.set_user_player(user["id"], pid)          # one import per account: it replaces the old one
    if old and old != pid:
        await store.delete(old)
    return {"id": pid, **result}


@app.get("/api/players/{pid}")
async def get_player(pid: str, request: Request):
    await _own_player(request, pid)
    store = get_store(request)
    got = await store.load(pid)
    if not got:
        raise HTTPException(404, "not found")
    player_d, meta = got[0], got[1]
    if meta.get("version") != RESULT_VERSION or "profile_keys" not in meta:   # stored before a change
        player = await _reparse(request, pid, player_d)
        result = compute_all(player)
        await store.save(pid, player.to_dict(), result)
        meta = split(result)[0]
    return {"id": pid, **meta}


@app.get("/api/players/{pid}/part")
async def get_part(pid: str, key: str, request: Request):
    """One path variant ("p:<id>|<variant>") or one profile page ("profile:<i>")."""
    await _own_player(request, pid)
    part = await get_store(request).load_part(pid, key)
    if part is None:
        raise HTTPException(404, "not found")
    return part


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
    await _own_player(request, pid)
    store = get_store(request)
    got = await store.load(pid)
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
    return {"id": pid, **split(result)[0]}


def mount_frontend(application: FastAPI):
    """Local dev only: in the Worker the frontend is served as static assets."""
    from fastapi.staticfiles import StaticFiles
    application.mount("/", StaticFiles(directory=ROOT / "frontend", html=True), name="frontend")
