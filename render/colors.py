"""Colours used by the renderer, as 0xAARRGGBB.

The alpha byte must be FF: with 00 the MLX draws nothing.
"""
from typing import Final

BACKGROUND: Final = 0xFF101418
ENTRY: Final = 0xFF2ECC71
EXIT: Final = 0xFFE74C3C
PATH: Final = 0xFFF1C40F
PATTERN: Final = 0xFF3A7BD5

WALL_COLORS: Final[tuple[int, ...]] = (
    0xFFFFFFFF,
    0xFF9B59B6,
    0xFF1ABC9C,
    0xFFE67E22,
)
