"""Registry of all paths. Each module exposes `models() -> list[PathModel]`."""
from __future__ import annotations

from ..engine import PathModel

TABS = [
    {"id": "econ", "title": "Экономика"},
    {"id": "hp", "title": "Здоровье"},
    {"id": "damage", "title": "Урон"},
]


def all_models() -> list[PathModel]:
    out: list[PathModel] = []
    from . import econ, hp, damage  # noqa: WPS433
    for mod in (econ, hp, damage):
        out.extend(mod.models())
    return out
