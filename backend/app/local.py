"""Local entry point: API + frontend. Run: uvicorn app.local:app"""
from .main import app, mount_frontend

mount_frontend(app)
