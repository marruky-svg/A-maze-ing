from dataclasses import dataclass


class ConfigError(Exception):
    """An exception for configurantion errors"""


@dataclass(frozen=True)
class Config:
    """A class that has all the configuration fields, including a extra."""
    width: int
    height: int
    entry_coord: tuple[int, int]
    exit_coord: tuple[int, int]
    output_file: str
    perfect: bool
    seed: int | None = None


    def _check_bounds(self, name: str, coord: tuple[int, int]) -> None:
        """Raise ConfigError if coord is outside the grid"""
        x, y = coord
        if not 0 <= x < self.width:
            txt = f"{name}: X={x} must be between 0 and {self.width - 1}"
            raise ConfigError(txt)
        if not 0 <= y < self.height:
            txt = f"{name}: Y={y} must be between 0 and {self.height - 1}"
            raise ConfigError(txt)

    def __post_init__(self) -> None:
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
