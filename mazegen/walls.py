"""Wall encoding and direction table for grid mazes."""
from enum import IntFlag
from typing import NamedTuple, Final


class Wall(IntFlag):
    """Bit flags for the four walls of a cell.

    Each wall is one bit, from the least significant to the most
    significant: N is bit 0 (1), E is bit 1 (2), S is bit 2 (4) and
    W is bit 3 (8). A bit set to 1 means that the wall in that
    direction is closed, so a cell with every wall closed is 15.
    """
    N = 1
    E = 2
    S = 4
    W = 8


ALL_WALLS = Wall.N | Wall.E | Wall.S | Wall.W


class Direction(NamedTuple):
    """One of the four directions of a grid.

    Attributes:
        letter: The direction as a letter: N, E, S or W.
        dx: Column offset from a cell to its neighbour in this direction.
        dy: Row offset from a cell to its neighbour in this direction.
        wall: The wall of the cell on this side.
        opposite: The same wall seen from the neighbour's side.
    """
    letter: str
    dx: int
    dy: int
    wall: Wall
    opposite: Wall


DIRECTIONS: Final[tuple[Direction, ...]] = (
    Direction("N", 0, -1, Wall.N, Wall.S),
    Direction("E", 1, 0, Wall.E, Wall.W),
    Direction("S", 0, 1, Wall.S, Wall.N),
    Direction("W", -1, 0, Wall.W, Wall.E)
    )
