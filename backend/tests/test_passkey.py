import hashlib
import os

from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.asymmetric import ec, padding, rsa
from fastapi.testclient import TestClient
from pathlib import Path

from app import main
from app.main import app
from app.store import FileStore
from app.webauthn import verify_es256, verify_rs256
from passkey_helper import Authenticator, sign_up

EX = Path(__file__).resolve().parents[2] / "examples" / "player.full.json"


def test_es256_and_rs256_against_cryptography():
    for _ in range(5):
        k = ec.generate_private_key(ec.SECP256R1())
        msg = os.urandom(50)
        sig = k.sign(msg, ec.ECDSA(hashes.SHA256()))
        n = k.public_key().public_numbers()
        x, y = n.x.to_bytes(32, "big"), n.y.to_bytes(32, "big")
        assert verify_es256(x, y, msg, sig)
        assert not verify_es256(x, y, msg + b"!", sig)
    r = rsa.generate_private_key(public_exponent=65537, key_size=2048)
    sig = r.sign(b"hello", padding.PKCS1v15(), hashes.SHA256())
    pn = r.public_key().public_numbers()
    n, e = pn.n.to_bytes(256, "big"), pn.e.to_bytes(3, "big")
    assert verify_rs256(n, e, b"hello", sig) and not verify_rs256(n, e, b"hellO", sig)


def test_sign_up_login_and_one_import(tmp_path):
    main._file_store = FileStore(tmp_path)
    c = TestClient(app)
    assert c.get("/api/auth/me").json()["user"] is None
    assert c.post("/api/players", content=EX.read_bytes()).status_code == 401
    a = sign_up(c)
    me = c.get("/api/auth/me").json()
    assert me["user"] and me["player_id"] is None
    pid = c.post("/api/players", content=EX.read_bytes(), headers={"X-Filename": "p.json"}).json()["id"]
    assert c.get("/api/auth/me").json()["player_id"] == pid
    # sign out, sign in again with the same passkey
    c.post("/api/auth/logout")
    assert c.get(f"/api/players/{pid}").status_code == 401
    r = c.post("/api/auth/login/finish", json=a.get(c.post("/api/auth/login/begin").json()))
    assert r.status_code == 200 and r.json()["player_id"] == pid
    assert c.get(f"/api/players/{pid}").status_code == 200
    # a replayed assertion (same counter, used challenge) is refused
    opts = c.post("/api/auth/login/begin").json()
    resp = a.get(opts)
    assert c.post("/api/auth/login/finish", json=resp).status_code == 200
    assert c.post("/api/auth/login/finish", json=resp).status_code == 400
    # a second import replaces the first one
    data2 = EX.read_bytes().replace(b'"steps"', b' "steps"', 1)
    pid2 = c.post("/api/players", content=data2, headers={"X-Filename": "p.json"}).json()["id"]
    assert pid2 != pid and c.get("/api/auth/me").json()["player_id"] == pid2
    assert not (tmp_path / f"{pid}.json").exists()
    # another account can't open it
    other = TestClient(app)
    sign_up(other)
    assert other.get(f"/api/players/{pid2}").status_code == 404


def test_wrong_origin_and_signature(tmp_path):
    main._file_store = FileStore(tmp_path)
    c = TestClient(app)
    bad = Authenticator(origin="https://evil.example")
    r = c.post("/api/auth/register/finish", json=bad.create(c.post("/api/auth/register/begin").json()))
    assert r.status_code == 400
    a = sign_up(c)
    resp = a.get(c.post("/api/auth/login/begin").json())
    resp["signature"] = Authenticator().get({"publicKey": {"challenge": "x"}})["signature"]
    assert c.post("/api/auth/login/finish", json=resp).status_code == 400


def test_stale_result_is_reparsed_from_raw(tmp_path):
    import json as _json
    from app.store import pack, unpack
    main._file_store = FileStore(tmp_path)
    c = TestClient(app)
    sign_up(c)
    pid = c.post("/api/players", content=EX.read_bytes(), headers={"X-Filename": "p.json"}).json()["id"]
    c.post(f"/api/players/{pid}/settings", json={"lab_speedup": 3})
    f = tmp_path / f"{pid}.json"
    d = _json.loads(f.read_text())
    r = unpack(d["result"]); r["version"] = -1; d["result"] = pack(r)
    d["player"]["workshop"] = {}                  # what an old parser stored
    f.write_text(_json.dumps(d))
    got = c.get(f"/api/players/{pid}").json()
    assert got["settings"]["lab_speedup"] == 3                       # settings kept
    assert _json.loads(f.read_text())["player"]["workshop"]          # parsed again from the file
