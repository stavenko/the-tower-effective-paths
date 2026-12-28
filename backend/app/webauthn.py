"""Minimal WebAuthn (passkey) verification in pure Python.

It runs unchanged locally and in the Cloudflare Python Worker (no native
crypto packages): a small CBOR decoder, ES256 (ECDSA P-256 / SHA-256) and
RS256 (RSASSA-PKCS1-v1_5 / SHA-256) signature checks. Attestation statements
are not checked (attestation "none"); what matters for login is that the
public key registered here signs later assertions.
"""
from __future__ import annotations

import base64
import hashlib
import json


class WebAuthnError(ValueError):
    pass


# ------------------------------------------------------------------ helpers

def b64url(b: bytes) -> str:
    return base64.urlsafe_b64encode(b).rstrip(b"=").decode()


def unb64url(s: str) -> bytes:
    s = s.strip()
    return base64.urlsafe_b64decode(s + "=" * (-len(s) % 4))


def cbor_decode(data: bytes, pos: int = 0):
    """Decode one CBOR item at pos -> (value, next_pos). Enough for WebAuthn."""
    if pos >= len(data):
        raise WebAuthnError("CBOR: unexpected end")
    ib = data[pos]
    mt, ai = ib >> 5, ib & 31
    pos += 1
    if ai < 24:
        val = ai
    elif ai in (24, 25, 26, 27):
        n = 1 << (ai - 24)
        val = int.from_bytes(data[pos:pos + n], "big")
        pos += n
    else:
        raise WebAuthnError("CBOR: indefinite lengths are not supported")
    if mt == 0:
        return val, pos
    if mt == 1:
        return -1 - val, pos
    if mt == 2:
        return bytes(data[pos:pos + val]), pos + val
    if mt == 3:
        return data[pos:pos + val].decode(), pos + val
    if mt == 4:
        out = []
        for _ in range(val):
            item, pos = cbor_decode(data, pos)
            out.append(item)
        return out, pos
    if mt == 5:
        out = {}
        for _ in range(val):
            k, pos = cbor_decode(data, pos)
            v, pos = cbor_decode(data, pos)
            out[k] = v
        return out, pos
    if mt == 7:
        return {20: False, 21: True, 22: None}.get(val), pos
    raise WebAuthnError(f"CBOR: major type {mt} is not supported")


# ------------------------------------------------------------------ ES256

_P = 2**256 - 2**224 + 2**192 + 2**96 - 1
_A = _P - 3
_B = 0x5AC635D8AA3A93E7B3EBBD55769886BC651D06B0CC53B0F63BCE3C3E27D2604B
_N = 0xFFFFFFFF00000000FFFFFFFFFFFFFFFFBCE6FAADA7179E84F3B9CAC2FC632551
_G = (0x6B17D1F2E12C4247F8BCE6E563A440F277037D812DEB33A0F4A13945D898C296,
      0x4FE342E2FE1A7F9B8EE7EB4A7C0F9E162BCE33576B315ECECBB6406837BF51F5)


def _on_curve(q) -> bool:
    x, y = q
    return 0 <= x < _P and 0 <= y < _P and (y * y - (x * x * x + _A * x + _B)) % _P == 0


# Jacobian coordinates (X, Y, Z), infinity has Z == 0
def _jdouble(p):
    x, y, z = p
    if z == 0 or y == 0:
        return (0, 1, 0)
    ysq = y * y % _P
    s = 4 * x * ysq % _P
    zsq = z * z % _P
    m = (3 * x * x + _A * zsq * zsq) % _P
    nx = (m * m - 2 * s) % _P
    ny = (m * (s - nx) - 8 * ysq * ysq) % _P
    nz = 2 * y * z % _P
    return (nx, ny, nz)


def _jadd(p, q):
    if p[2] == 0:
        return q
    if q[2] == 0:
        return p
    x1, y1, z1 = p
    x2, y2, z2 = q
    z1s, z2s = z1 * z1 % _P, z2 * z2 % _P
    u1, u2 = x1 * z2s % _P, x2 * z1s % _P
    s1, s2 = y1 * z2s * z2 % _P, y2 * z1s * z1 % _P
    if u1 == u2:
        return _jdouble(p) if s1 == s2 else (0, 1, 0)
    h, r = (u2 - u1) % _P, (s2 - s1) % _P
    h2 = h * h % _P
    h3 = h * h2 % _P
    u1h2 = u1 * h2 % _P
    nx = (r * r - h3 - 2 * u1h2) % _P
    ny = (r * (u1h2 - nx) - s1 * h3) % _P
    nz = h * z1 * z2 % _P
    return (nx, ny, nz)


def _shamir(u1: int, u2: int, q):
    """u1*G + u2*Q in one pass."""
    g, qj = (_G[0], _G[1], 1), (q[0], q[1], 1)
    gq = _jadd(g, qj)
    acc = (0, 1, 0)
    for i in range(max(u1.bit_length(), u2.bit_length()) - 1, -1, -1):
        acc = _jdouble(acc)
        b1, b2 = (u1 >> i) & 1, (u2 >> i) & 1
        if b1 and b2:
            acc = _jadd(acc, gq)
        elif b1:
            acc = _jadd(acc, g)
        elif b2:
            acc = _jadd(acc, qj)
    return acc


def _der_sig(sig: bytes) -> tuple[int, int]:
    def read_int(pos):
        if sig[pos] != 0x02:
            raise WebAuthnError("bad DER signature")
        ln = sig[pos + 1]
        return int.from_bytes(sig[pos + 2:pos + 2 + ln], "big"), pos + 2 + ln
    if len(sig) < 8 or sig[0] != 0x30:
        raise WebAuthnError("bad DER signature")
    pos = 2 if sig[1] < 0x80 else 2 + (sig[1] & 0x7F)
    r, pos = read_int(pos)
    s, _ = read_int(pos)
    return r, s


def verify_es256(x: bytes, y: bytes, msg: bytes, sig: bytes) -> bool:
    q = (int.from_bytes(x, "big"), int.from_bytes(y, "big"))
    if not _on_curve(q):
        return False
    r, s = _der_sig(sig)
    if not (1 <= r < _N and 1 <= s < _N):
        return False
    e = int.from_bytes(hashlib.sha256(msg).digest(), "big")
    w = pow(s, -1, _N)
    X, _, Z = _shamir(e * w % _N, r * w % _N, q)
    if Z == 0:
        return False
    zinv = pow(Z, -1, _P)
    return (X * zinv * zinv % _P) % _N == r


# ------------------------------------------------------------------ RS256

_SHA256_PREFIX = bytes.fromhex("3031300d060960864801650304020105000420")


def verify_rs256(n: bytes, e: bytes, msg: bytes, sig: bytes) -> bool:
    nn, ee = int.from_bytes(n, "big"), int.from_bytes(e, "big")
    k = (nn.bit_length() + 7) // 8
    if len(sig) != k:
        return False
    m = pow(int.from_bytes(sig, "big"), ee, nn).to_bytes(k, "big")
    t = _SHA256_PREFIX + hashlib.sha256(msg).digest()
    return m == b"\x00\x01" + b"\xff" * (k - len(t) - 3) + b"\x00" + t


# ------------------------------------------------------------------ keys

def cose_to_key(cose: dict) -> dict:
    """COSE_Key -> stored public key {alg, ...} (base64url fields)."""
    kty, alg = cose.get(1), cose.get(3)
    if kty == 2 and alg == -7 and cose.get(-1) == 1:
        return {"alg": -7, "x": b64url(cose[-2]), "y": b64url(cose[-3])}
    if kty == 3 and alg == -257:
        return {"alg": -257, "n": b64url(cose[-1]), "e": b64url(cose[-2])}
    raise WebAuthnError(f"unsupported key type {kty}/{alg}")


def verify_sig(key: dict, msg: bytes, sig: bytes) -> bool:
    if key["alg"] == -7:
        return verify_es256(unb64url(key["x"]), unb64url(key["y"]), msg, sig)
    if key["alg"] == -257:
        return verify_rs256(unb64url(key["n"]), unb64url(key["e"]), msg, sig)
    return False


# ------------------------------------------------------------------ ceremonies

def _client_data(raw: bytes, kind: str, origin: str) -> dict:
    try:
        cd = json.loads(raw.decode())
    except (UnicodeDecodeError, ValueError):
        raise WebAuthnError("bad clientDataJSON")
    if cd.get("type") != kind:
        raise WebAuthnError("wrong ceremony type")
    if cd.get("origin") != origin:
        raise WebAuthnError("wrong origin")
    return cd


def _auth_data(ad: bytes, rp_id: str) -> tuple[int, int, int]:
    if len(ad) < 37:
        raise WebAuthnError("short authenticatorData")
    if ad[:32] != hashlib.sha256(rp_id.encode()).digest():
        raise WebAuthnError("wrong rpId")
    flags = ad[32]
    if not flags & 0x01:
        raise WebAuthnError("user not present")
    return flags, int.from_bytes(ad[33:37], "big"), 37


def challenge_of(client_data_json_b64: str) -> str:
    """The challenge a response answers (to look the stored one up)."""
    try:
        return json.loads(unb64url(client_data_json_b64).decode()).get("challenge", "")
    except (ValueError, UnicodeDecodeError):
        raise WebAuthnError("bad clientDataJSON")


def verify_registration(resp: dict, challenge: str, origin: str, rp_id: str) -> dict:
    """resp: {id, clientDataJSON, attestationObject} (base64url).
    Returns {cred_id, key, sign_count}."""
    cd = _client_data(unb64url(resp["clientDataJSON"]), "webauthn.create", origin)
    if cd.get("challenge") != challenge:
        raise WebAuthnError("wrong challenge")
    att, _ = cbor_decode(unb64url(resp["attestationObject"]))
    ad = att.get("authData") if isinstance(att, dict) else None
    if not isinstance(ad, bytes):
        raise WebAuthnError("no authData")
    flags, count, pos = _auth_data(ad, rp_id)
    if not flags & 0x40:
        raise WebAuthnError("no credential in authData")
    pos += 16                                         # aaguid
    ln = int.from_bytes(ad[pos:pos + 2], "big")
    cred_id = ad[pos + 2:pos + 2 + ln]
    cose, _ = cbor_decode(ad, pos + 2 + ln)
    if b64url(cred_id) != resp.get("id"):
        raise WebAuthnError("credential id mismatch")
    return {"cred_id": b64url(cred_id), "key": cose_to_key(cose), "sign_count": count}


def verify_assertion(resp: dict, challenge: str, origin: str, rp_id: str,
                     key: dict, stored_count: int) -> int:
    """resp: {id, clientDataJSON, authenticatorData, signature}. Returns the new sign count."""
    raw_cd = unb64url(resp["clientDataJSON"])
    cd = _client_data(raw_cd, "webauthn.get", origin)
    if cd.get("challenge") != challenge:
        raise WebAuthnError("wrong challenge")
    ad = unb64url(resp["authenticatorData"])
    _, count, _ = _auth_data(ad, rp_id)
    if not verify_sig(key, ad + hashlib.sha256(raw_cd).digest(), unb64url(resp["signature"])):
        raise WebAuthnError("bad signature")
    if count and stored_count and count <= stored_count:
        raise WebAuthnError("sign counter went back (cloned key?)")
    return count
