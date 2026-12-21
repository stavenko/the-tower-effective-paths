"""Parser of the game's own player files.

Supported: the official JSON export tool_export.json (see tool_export.py).
The private save playerInfo.dat ("TDS1" header) is encrypted: it is refused
with an explanation of how to make the export instead.
"""
from __future__ import annotations

import json

from ..player import PlayerState

HOW_TO_EXPORT = (
    "В игре: 5 раз тапнуть по своему Player ID, затем Settings → Toggles → "
    "External Tools Export → Manual Export. Загрузите получившийся tool_export.json."
)


def parse_game_file(filename: str, data: bytes) -> PlayerState:
    from . import ParseError
    from .tool_export import is_tool_export, parse_tool_export
    if data[:4] == b"TDS1":
        raise ParseError("playerInfo.dat зашифрован и не читается. " + HOW_TO_EXPORT)
    try:
        obj = json.loads(data.decode("utf-8-sig"))
    except (UnicodeDecodeError, json.JSONDecodeError):
        obj = None
    if is_tool_export(obj):
        return parse_tool_export(obj)
    raise ParseError("Неизвестный формат файла. " + HOW_TO_EXPORT)
