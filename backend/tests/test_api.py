from pathlib import Path

from fastapi.testclient import TestClient

from app import main
from app.local import app
from app.store import FileStore

EX = Path(__file__).resolve().parents[2] / "examples" / "player.full.json"


def test_upload_get_settings(tmp_path):
    main._file_store = FileStore(tmp_path)
    c = TestClient(app)
    r = c.post("/api/players", content=EX.read_bytes(), headers={"X-Filename": "player.full.json"})
    assert r.status_code == 200, r.text
    d = r.json()
    assert len(d["paths"]) == 11 and d["profile"]["sections"]
    pid = d["id"]
    assert c.get(f"/api/players/{pid}").json()["id"] == pid
    r = c.post(f"/api/players/{pid}/settings", json={"steps": 10})
    assert r.status_code == 200
    assert all(len(p["steps"]) <= 10 for p in r.json()["paths"])
    assert c.get("/api/players/nope").status_code == 404
    assert c.get("/").status_code == 200 and "Effective Paths" in c.get("/").text


def test_bad_file():
    c = TestClient(app)
    r = c.post("/api/players", content=b"\x00\x01garbage", headers={"X-Filename": "x.dat"})
    assert r.status_code == 422


def test_settings_extra_toggle(tmp_path):
    main._file_store = FileStore(tmp_path)
    c = TestClient(app)
    pid = c.post("/api/players", content=EX.read_bytes(), headers={"X-Filename": "player.full.json"}).json()["id"]
    r = c.post(f"/api/players/{pid}/settings", json={"extra": {"regen_include_wall": False, "junk": 1}}).json()
    assert r["settings"]["extra"]["regen_include_wall"] is False and "junk" not in r["settings"]["extra"]
    assert r["settings"]["extra"]["hp_include_recovery"] is True       # other inputs kept
    assert not next(p for p in r["paths"] if p["id"] == "hp.regen")["steps"]
    r = c.post(f"/api/players/{pid}/settings", json={"extra": {"regen_include_wall": True}}).json()
    assert next(p for p in r["paths"] if p["id"] == "hp.regen")["steps"]
