"""A software authenticator for tests (uses `cryptography`, tests only)."""
import hashlib
import json
import os

from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.asymmetric import ec

from app.webauthn import b64url


def cbor(v) -> bytes:
    def head(mt, n):
        if n < 24:
            return bytes([mt << 5 | n])
        for ai, size in ((24, 1), (25, 2), (26, 4), (27, 8)):
            if n < 1 << (8 * size):
                return bytes([mt << 5 | ai]) + n.to_bytes(size, "big")
    if isinstance(v, bool):
        return bytes([0xF5 if v else 0xF4])
    if isinstance(v, int):
        return head(0, v) if v >= 0 else head(1, -1 - v)
    if isinstance(v, bytes):
        return head(2, len(v)) + v
    if isinstance(v, str):
        b = v.encode()
        return head(3, len(b)) + b
    if isinstance(v, list):
        return head(4, len(v)) + b"".join(cbor(x) for x in v)
    if isinstance(v, dict):
        return head(5, len(v)) + b"".join(cbor(k) + cbor(x) for k, x in v.items())
    raise TypeError(v)


class Authenticator:
    def __init__(self, origin="http://testserver", rp_id="testserver"):
        self.origin, self.rp_id = origin, rp_id
        self.key = ec.generate_private_key(ec.SECP256R1())
        self.cred_id = os.urandom(16)
        self.count = 0

    def _cd(self, kind, challenge):
        return json.dumps({"type": kind, "challenge": challenge, "origin": self.origin}).encode()

    def create(self, options):
        pk = self.key.public_key().public_numbers()
        cose = {1: 2, 3: -7, -1: 1, -2: pk.x.to_bytes(32, "big"), -3: pk.y.to_bytes(32, "big")}
        ad = (hashlib.sha256(self.rp_id.encode()).digest() + bytes([0x45]) + (0).to_bytes(4, "big")
              + bytes(16) + len(self.cred_id).to_bytes(2, "big") + self.cred_id + cbor(cose))
        att = cbor({"fmt": "none", "attStmt": {}, "authData": ad})
        return {"id": b64url(self.cred_id), "clientDataJSON": b64url(self._cd("webauthn.create", options["publicKey"]["challenge"])),
                "attestationObject": b64url(att)}

    def get(self, options):
        self.count += 1
        cd = self._cd("webauthn.get", options["publicKey"]["challenge"])
        ad = hashlib.sha256(self.rp_id.encode()).digest() + bytes([0x05]) + self.count.to_bytes(4, "big")
        sig = self.key.sign(ad + hashlib.sha256(cd).digest(), ec.ECDSA(hashes.SHA256()))
        return {"id": b64url(self.cred_id), "clientDataJSON": b64url(cd),
                "authenticatorData": b64url(ad), "signature": b64url(sig)}


def sign_up(client) -> Authenticator:
    a = Authenticator()
    r = client.post("/api/auth/register/finish", json=a.create(client.post("/api/auth/register/begin").json()))
    assert r.status_code == 200, r.text
    return a
