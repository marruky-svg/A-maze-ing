"""Wall encoding and direction table for grid mazes."""
from enum import IntFlag
from typing import NamedTuple, Final


class Wall(IntFlag):
    """Represent a set of 4 bits,
    from the least significant, 0, to the most, 3.
    Where N stads for the first bit, then E, S and the most
    sigficant bit is W, each one represent the power of 2. The sum of all
    four bits are 15. If the bit is 1, it means that the wall in that
    direction is closed.
    """
    N = 1
    E = 2
    S = 4
    W = 8


ALL_WALLS: Final[Wall] = Wall.N | Wall.E | Wall.S | Wall.W


class Direction(NamedTuple):
    """A direction in a grid, letter is the direction itself,
    dx, dy are the displacement, wall is the wall that will be opened
    and it respective opposite wall."""
    letter: str
    dx: int
    dy: int
    wall: Wall
    opposite: Wall


DIRECTIONS: Final[tuple[Direction, ...]] = (
    Direction("N", 0, -1, Wall.N, Wall.S),
    Direction("E", 1, 0, Wall.E, Wall.W),
    Direction("S", 0, 1, Wall.S, Wall.N),
    Direction("W", -1, 0, Wall.W, Wall.E),
    )


