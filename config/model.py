"""Validated configuration of the maze program, and its error type."""
from dataclasses import dataclass
from typing import Final


DEFAULT_PERFECT: Final = False


class ConfigError(Exception):
    """Raised when the configuration file is unreadable or invalid."""


@dataclass(frozen=True)
class Config:
    """All the settings read from the configuration file.

    A Config is always valid: __post_init__ checks every rule that
    involves more than one field, so an invalid one is never created.

    Attributes:
        width: Number of columns of the maze, greater than zero.
        height: Number of rows of the maze, greater than zero.
        entry_coord: (x, y) of the entry cell, inside the grid.
        exit_coord: (x, y) of the exit cell, inside the grid and
            different from the entry.
        output_file: Path of the output file, not empty.
        perfect: True for a perfect maze, False for Pac-Man mode.
        seed: Seed of the random generator, or None for a random one.
    """
    width: int
    height: int
    entry_coord: tuple[int, int]
    exit_coord: tuple[int, int]
    output_file: str
    perfect: bool = DEFAULT_PERFECT
    seed: int | None = None

    def _check_bounds(self, name: str, coord: tuple[int, int]) -> None:
        """Raise ConfigError if coord is outside the grid."""
        x, y = coord
        if not 0 <= x < self.width:
            txt = f"{name}: X={x} must be between 0 and {self.width - 1}"
            raise ConfigError(txt)
        if not 0 <= y < self.height:
            txt = f"{name}: Y={y} must be between 0 and {self.height - 1}"
            raise ConfigError(txt)

    def __post_init__(self) -> None:
        """Raise ConfigError if the fields are inconsistent together."""
        if self.width <= 0:
            raise ConfigError("Width must be greater than zero")
        if self.height <= 0:
            raise ConfigError("Height must be greater than zero")
        self._check_bounds("entry", self.entry_coord)
        self._check_bounds("exit", self.exit_coord)
        if self.entry_coord == self.exit_coord:
            raise ConfigError("Entry and Exit must be different")
        if not self.output_file:
            raise ConfigError("Output file can't be blank")
