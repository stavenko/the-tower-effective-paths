"""Cloudflare Python Worker entry: FastAPI app from app/main.py.

Static files (frontend/) are served by Workers Static Assets; only /api/*
reaches Python. D1 is available as env.DB (see app/store.py).

Everything is imported and all data tables are parsed at module level on
purpose: Python Workers take a memory snapshot of top-level state at deploy
time, so cold starts don't pay for imports or JSON parsing.
"""
import asgi
from workers import WorkerEntrypoint

from app.main import app
from app import datafiles
from app.paths import all_models

try:
    import gamedata

    for _rel in gamedata.FILES:
        datafiles.load_json(_rel)
except ImportError:
    pass
all_models()


class Default(WorkerEntrypoint):
    async def fetch(self, request):
        return await asgi.fetch(app, request.js_object, self.env)
