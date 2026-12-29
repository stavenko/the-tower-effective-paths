from pathlib import Path

from fastapi.testclient import TestClient

from app import main
from app.local import app
from app.store import FileStore
from passkey_helper import sign_up

EX = Path(__file__).resolve().parents[2] / "examples" / "player.full.json"


def test_upload_get_settings(tmp_path):
    main._file_store = FileStore(tmp_path)
    c = TestClient(app)
    sign_up(c)
    r = c.post("/api/players", content=EX.read_bytes(), headers={"X-Filename": "player.full.json"})
    assert r.status_code == 200, r.text
    d = r.json()
    assert len({p["id"] for p in d["paths"]}) == 11 and d["profile"]["sections"]
    pid = d["id"]
    assert c.get(f"/api/players/{pid}").json()["id"] == pid
    r = c.post(f"/api/players/{pid}/settings", json={"lab_speedup": 2})
    assert r.status_code == 200 and r.json()["settings"]["lab_speedup"] == 2
    assert c.get("/api/players/nope").status_code == 404
    assert c.get("/").status_code == 200 and "Effective Paths" in c.get("/").text


def test_bad_file(tmp_path):
    main._file_store = FileStore(tmp_path)
    c = TestClient(app)
    sign_up(c)
    sign_up(c)
    r = c.post("/api/players", content=b"\x00\x01garbage", headers={"X-Filename": "x.dat"})
    assert r.status_code == 422


def test_settings_extra_toggle(tmp_path):
    main._file_store = FileStore(tmp_path)
    c = TestClient(app)
    sign_up(c)
    pid = c.post("/api/players", content=EX.read_bytes(), headers={"X-Filename": "player.full.json"}).json()["id"]
    r = c.post(f"/api/players/{pid}/settings", json={"extra": {"regen_include_wall": False, "junk": 1}}).json()
    assert r["settings"]["extra"]["regen_include_wall"] is False and "junk" not in r["settings"]["extra"]
    assert r["settings"]["extra"]["hp_include_recovery"] is True       # other inputs kept
    regen = {p["variant"]["regen_include_wall"]: p for p in r["paths"]
             if p["id"] == "hp.regen" and p["variant"]["cost_mode"] == "D+FT"}
    steps = {w: c.get(f"/api/players/{pid}/part", params={"key": e["key"]}).json()["steps"] for w, e in regen.items()}
    assert not steps[False] and steps[True]                        # both variants precomputed, fetched one by one
    assert len(c.get(f"/api/players/{pid}").content) < 400_000      # the page gets the small part only
