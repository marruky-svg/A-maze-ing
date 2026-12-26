"""Shortest-path search (breadth-first search) on a wall-mask maze grid.
"""
import mazegen.walls as walls
from collections.abc import Sequence
from collections import deque
from typing import Final


STEP_TO_LETTER: Final[dict[tuple[int, int], str]] = {
    (d.dx, d.dy): d.letter for d in walls.DIRECTIONS
}


def _find_neighbours(grid: Sequence[Sequence[walls.Wall]],
                     x: int,
                     y: int
                     ) -> list[tuple[int, int]]:
    """Return the cells reachable from (x, y) in one step.

    A neighbour is reachable when it is inside the grid and
    the wall between the two cells is open. Neighbours come in
    the order of DIRECTIONS (N, E, S, W).
"""
    neighbours: list[tuple[int, int]] = []
    width = len(grid[0])
    height = len(grid)
    for direction in walls.DIRECTIONS:
        result_x = x + direction.dx
        if not 0 <= result_x < width:
            continue
        result_y = y + direction.dy
        if not 0 <= result_y < height:
            continue
        if grid[y][x] & direction.wall:
            continue
        neighbours.append((result_x, result_y))
    return neighbours


def shortest_path(grid: Sequence[Sequence[walls.Wall]],
                  start: tuple[int, int],
                  end: tuple[int, int]
                  ) -> list[tuple[int, int]]:
    """Find a shortest path between two cells of a maze.

    Args:
        grid: Maze as rows of 4-bit wall masks (bit set = wall closed),
            indexed grid[y][x]. Plain ints and Wall values both work.
        start: (x, y) of the first cell of the path.
        end: (x, y) of the last cell of the path.

    Returns:
        The cells from start to end, both included. When several paths
        have the same length, the one found first in N, E, S, W order
        is returned, so the result is always the same for a given maze.

    Raises:
        ValueError: If end cannot be reached from start.
"""
    came_from: dict[tuple[int, int],
                    tuple[int, int] | None] = {start: None}
    queue: deque[tuple[int, int]] = deque()
    queue.append(start)
    while queue:
        vertex = queue.popleft()
        if vertex == end:
            break
        vertex_x, vertex_y = vertex
        neighbours = _find_neighbours(grid, vertex_x, vertex_y)
        for neighbour in neighbours:
            if neighbour not in came_from:
                came_from[neighbour] = vertex
                queue.append(neighbour)
    if end not in came_from:
        msg = f"no path from {start} to {end}: the exit cannot be reached"
        raise ValueError(msg)
    path: list[tuple[int, int]] = [end,]
    path_walker: tuple[int, int] | None = end
    while path_walker is not None:
        key = came_from[path_walker]
        if key is not None:
            path.append(key)
        path_walker = key
    path.reverse()
    return path


def path_to_letters(cells: Sequence[tuple[int, int]]) -> str:
    """Convert a path of cells into its N/E/S/W letters.

    Args:
        cells: Consecutive (x, y) cells of a path, such as the result of
            shortest_path. Each cell must be a neighbour of the next one.

    Returns:
        One letter per step between two cells, so len(cells) - 1 letters.
        A path with a single cell (or none) gives an empty string.

    Raises:
        ValueError: If two consecutive cells are not neighbours.
"""
    letters: list[str] = []
    for i, (a, b) in enumerate(zip(cells, cells[1:])):
        (ax, ay), (bx, by) = a, b
        step = (bx - ax, by - ay)
        direction = STEP_TO_LETTER.get(step)
        if direction is None:
            msg = (f"cells {a} and {b} at "
                   f"steps {i} and {i + 1} are not neighbours")
            raise ValueError(msg)
        letters.append(direction)
    return "".join(letters)
