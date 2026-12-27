"""Tests for the first part of MazeGenerator: setup and grid operations."""
import pytest

from mazegen.generator import MazeGenerator
from mazegen.walls import ALL_WALLS, DIRECTIONS, Direction, Wall


def by_letter(letter: str) -> Direction:
    """Return the direction with the given letter (N, E, S or W)."""
    return next(d for d in DIRECTIONS if d.letter == letter)


def make(width: int = 5, height: int = 3) -> MazeGenerator:
    """Build a generator with entry and exit in opposite corners."""
    return MazeGenerator(width, height, (0, 0), (width - 1, height - 1),
                         seed=42)


# --- validation -----------------------------------------------------------

@pytest.mark.parametrize("width, height", [(0, 3), (5, 0), (-1, 3)])
def test_rejects_non_positive_dimensions(width: int, height: int) -> None:
    with pytest.raises(ValueError, match="greater than 0"):
        MazeGenerator(width, height, (0, 0), (0, 1))


@pytest.mark.parametrize("entry, exit_", [
    ((5, 0), (4, 2)),     # entry x == width
    ((0, 3), (4, 2)),     # entry y == height
    ((-1, 0), (4, 2)),    # negative entry
    ((0, 0), (4, 3)),     # exit y == height
])
def test_rejects_coordinates_outside_grid(entry: tuple[int, int],
                                          exit_: tuple[int, int]) -> None:
    with pytest.raises(ValueError):
        MazeGenerator(5, 3, entry, exit_)


def test_rejects_entry_equal_to_exit() -> None:
    with pytest.raises(ValueError, match="different"):
        MazeGenerator(5, 3, (2, 1), (2, 1))


def test_accepts_coordinates_on_the_last_row_and_column() -> None:
    MazeGenerator(5, 3, (4, 0), (0, 2))


# --- grid -----------------------------------------------------------------

def test_grid_has_height_rows_of_width_cells() -> None:
    gen = make(5, 3)
    assert len(gen.grid) == 3
    assert all(len(row) == 5 for row in gen.grid)


def test_grid_starts_fully_closed() -> None:
    gen = make()
    assert all(cell == ALL_WALLS for row in gen.grid for cell in row)


def test_rows_are_independent_lists() -> None:
    gen = make()
    gen.grid[0][1] = Wall.N
    assert gen.grid[1][1] == ALL_WALLS
    assert gen.grid[2][1] == ALL_WALLS


# --- neighbours -----------------------------------------------------------

def test_corner_has_two_neighbours() -> None:
    gen = make(5, 3)
    found = {(nx, ny, d.letter) for nx, ny, d in gen._neighbours(0, 0)}
    assert found == {(1, 0, "E"), (0, 1, "S")}


def test_border_cell_has_three_neighbours() -> None:
    gen = make(5, 3)
    found = {(nx, ny, d.letter) for nx, ny, d in gen._neighbours(2, 0)}
    assert found == {(3, 0, "E"), (2, 1, "S"), (1, 0, "W")}


def test_opposite_corner_has_two_neighbours() -> None:
    gen = make(5, 3)
    found = {(nx, ny, d.letter) for nx, ny, d in gen._neighbours(4, 2)}
    assert found == {(4, 1, "N"), (3, 2, "W")}


def test_middle_cell_has_four_neighbours() -> None:
    gen = make(5, 3)
    assert len(gen._neighbours(2, 1)) == 4


def test_neighbours_come_in_table_order() -> None:
    gen = make(5, 3)
    letters = [d.letter for _, _, d in gen._neighbours(2, 1)]
    assert letters == ["N", "E", "S", "W"]


# --- open_wall ------------------------------------------------------------

def test_open_wall_east_changes_both_cells() -> None:
    gen = make(3, 2)
    gen._open_wall(0, 0, by_letter("E"))
    assert gen.grid[0][0] == 13          # A lost its East wall
    assert gen.grid[0][1] == 7           # B lost its West wall


def test_open_wall_south_changes_both_cells() -> None:
    gen = make(3, 2)
    gen._open_wall(1, 0, by_letter("S"))
    assert Wall.S not in gen.grid[0][1]
    assert Wall.N not in gen.grid[1][1]


def test_open_wall_touches_only_two_cells() -> None:
    gen = make(5, 3)
    gen._open_wall(2, 1, by_letter("E"))
    changed = [(x, y) for y, row in enumerate(gen.grid)
               for x, cell in enumerate(row) if cell != ALL_WALLS]
    assert sorted(changed) == [(2, 1), (3, 1)]


@pytest.mark.parametrize("x, y, letter", [
    (0, 0, "W"), (0, 0, "N"), (4, 2, "E"), (4, 2, "S"),
])
def test_open_wall_on_border_raises(x: int, y: int, letter: str) -> None:
    gen = make(5, 3)
    with pytest.raises(ValueError, match="no neighbour"):
        gen._open_wall(x, y, by_letter(letter))


def test_failed_open_wall_leaves_grid_untouched() -> None:
    gen = make(5, 3)
    with pytest.raises(ValueError):
        gen._open_wall(0, 0, by_letter("W"))
    assert all(cell == ALL_WALLS for row in gen.grid for cell in row)
