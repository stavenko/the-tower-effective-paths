"""Parser of the game's own player export file.

The format is not known yet (no sample file). Until then only the app's
own JSON player state (see app/player.py) is accepted.
"""
from __future__ import annotations

from ..player import PlayerState


def parse_game_file(filename: str, data: bytes) -> PlayerState:
    from . import ParseError
    raise ParseError(
        "Формат файла игры пока не поддерживается: нужен образец файла. "
        "Сейчас принимается JSON состояния игрока (см. examples/)."
    )
