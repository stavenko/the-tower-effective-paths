"""Turn an uploaded player file into a PlayerState."""
from __future__ import annotations

import json

from ..player import PlayerState


class ParseError(ValueError):
    pass


def parse_player_file(filename: str, data: bytes) -> PlayerState:
    text = None
    try:
        text = data.decode("utf-8-sig")
    except UnicodeDecodeError:
        pass
    if text is not None:
        try:
            obj = json.loads(text)
        except json.JSONDecodeError:
            obj = None
        if isinstance(obj, dict) and ("labs" in obj or "settings" in obj or "workshop" in obj):
            return PlayerState.from_dict(obj)
    from .game_file import parse_game_file
    return parse_game_file(filename, data)
