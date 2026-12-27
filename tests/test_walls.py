"""Tests for the wall encoding and the direction table."""
from mazegen.walls import ALL_WALLS, DIRECTIONS, Wall


def test_all_walls_is_15() -> None:
    assert ALL_WALLS == 15


def test_every_wall_is_a_single_bit() -> None:
    for w in Wall:
        assert int(w) in (1, 2, 4, 8), w


def test_walls_are_distinct_bits() -> None:
    values = [int(w) for w in Wall]
    assert len(values) == 4
    assert len(set(values)) == 4


def test_every_direction_has_opposite() -> None:
    for d in DIRECTIONS:
        assert any(
            o.wall == d.opposite and o.dx == -d.dx and o.dy == -d.dy
            for o in DIRECTIONS
        ), d


def test_direction_letters() -> None:
    assert "".join(d.letter for d in DIRECTIONS) == "NESW"
