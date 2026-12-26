from collections.abc import Set as AbstractSet


PATTERN_42 = (
    "X.X.XXX",
    "X.X...X",
    "XXX.XXX",
    "..X.X..",
    "..X.XXX",
)


PATTERN_WIDTH = len(PATTERN_42[0])
PATTERN_HEIGHT = len(PATTERN_42)


def pattern_cells(x0: int, y0: int) -> frozenset[tuple[int, int]]:
    """Return the closed cells of the 42 pattern, top-left corner at (x0, y0)."""
    cells_42: set[tuple[int, int]] = set()
    for row, line in enumerate(PATTERN_42):
        for col, char in enumerate(line):
            if char == "X":
                cells_42.add((x0 + col, y0 + row))
    return frozenset(cells_42)


def pattern_fits(width: int,
                 height: int,
                 x0: int,
                 y0: int
                 ) -> bool:
    """Return True if the pattern fits at (x0, y0)
    with a one-cell margin on every side.
"""
    if not (1 <= x0 <= width - PATTERN_WIDTH - 1):
        return False
    if not (1 <= y0 <= height - PATTERN_HEIGHT - 1):
        return False
    return True


def candidate_origins(width: int, height: int) -> list[tuple[int, int]]:
    origins: list[tuple[int, int]] = []
    for y0 in range(height - 1):
        for x0 in range(width - 1):
            if pattern_fits(width, height, x0, y0):
                origins.append((x0, y0))
    cx = (width - PATTERN_WIDTH) // 2
    cy = (height - PATTERN_HEIGHT) // 2
    return sorted(origins, key=lambda o: abs(o[0] - cx) + abs(o[1] - cy))


def place_pattern(width: int,
                  height: int,
                  forbidden: AbstractSet[tuple[int, int]]
                  ) -> frozenset[tuple[int, int]]:
    for origin in candidate_origins(width, height):
        x0, y0 = origin
        cells = pattern_cells(x0, y0)
        if not forbidden.isdisjoint(cells):
            continue
        return cells
    return frozenset()
