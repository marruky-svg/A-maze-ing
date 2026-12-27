"""Random maze generation on a rectangular grid of wall-mask cells."""
import random
import mazegen.walls as walls
import mazegen.solver as solver
import mazegen.pattern as pattern


class MazeGenerator:
    """Generate random mazes on a rectangular grid.

    Each cell of ``grid`` holds its four walls as a ``Wall`` value
    (bit set = wall closed), indexed ``grid[y][x]``. A perfect maze has
    exactly one path between any two cells; a non-perfect one (Pac-Man
    mode) has no dead ends except the ones forced by the 42 pattern and
    at least two loops. A 42 pattern of fully closed cells is drawn
    when the grid is large enough.
    """

    def __init__(self,
                 width: int,
                 height: int,
                 entry: tuple[int, int],
                 exit_: tuple[int, int],
                 perfect: bool = True,
                 seed: int | None = None
                 ) -> None:
        """Set up a generator; call generate() to build a maze.

        Args:
            width: Number of columns of the grid.
            height: Number of rows of the grid.
            entry: (x, y) of the entry cell.
            exit_: (x, y) of the exit cell.
            perfect: True for a perfect maze, False for Pac-Man mode.
            seed: Seed of the random generator. The same seed always
                gives the same sequence of mazes; None picks a random one.

        Raises:
            ValueError: If the size is not positive, or if the entry or
                the exit is outside the grid, or if they are the same cell.
        """
        self.width = width
        self.height = height
        self.entry = entry
        self.exit = exit_
        self.perfect = perfect
        self.seed = seed
        self._validate()
        self.pattern_cells = pattern.place_pattern(
            self.width, self.height, self._forbidden_cells()
        )
        self._rng = random.Random(self.seed)
        self._reset()

    @property
    def solution_letters(self) -> str:
        """The shortest path from entry to exit as N/E/S/W letters."""
        return solver.path_to_letters(self.solution)

    def _forbidden_cells(self) -> set[tuple[int, int]]:
        """Return the cells the 42 pattern must not cover.

        The entry and the exit always, and the centre of the grid in
        Pac-Man mode. The corners are kept free by the pattern margin.
        """
        forbidden = {self.entry, self.exit}
        if not self.perfect:
            cx = self.width // 2
            cy = self.height // 2
            forbidden.add((cx, cy))
        return forbidden

    def _reset(self) -> None:
        """Close every wall and clear all the state of the last maze."""
        self.grid = [[walls.ALL_WALLS] * self.width
                     for _ in range(self.height)]
        self.visited: set[tuple[int, int]] = set(self.pattern_cells)
        self.solution: list[tuple[int, int]] = []

    def _in_grid(self, x: int, y: int) -> bool:
        """Return True if (x, y) is inside the grid."""
        return 0 <= x < self.width and 0 <= y < self.height

    def _neighbours(self,
                    x: int,
                    y: int
                    ) -> list[tuple[int, int, walls.Direction]]:
        """Return the in-grid neighbours of (x, y), each with its direction."""
        neighbours: list[tuple[int, int, walls.Direction]] = []
        for direction in walls.DIRECTIONS:
            result_x = x + direction.dx
            if not 0 <= result_x < self.width:
                continue
            result_y = y + direction.dy
            if not 0 <= result_y < self.height:
                continue
            neighbours.append((result_x, result_y, direction))
        return neighbours

    def _open_wall(self,
                   x: int,
                   y: int,
                   d: walls.Direction) -> None:
        """Remove the wall between (x, y) and its neighbour in direction d.

        Both sides of the wall are opened, so the grid stays coherent.

        Raises:
            ValueError: If there is no neighbour in direction d.
        """
        nx = x + d.dx
        ny = y + d.dy
        if not self._in_grid(nx, ny):
            t = f"Can't open Wall {d.letter} of cell ({x}, {y}): no neighbour"
            raise ValueError(t)
        self.grid[y][x] = self.grid[y][x] & ~d.wall
        self.grid[ny][nx] = self.grid[ny][nx] & ~d.opposite

    def _check_bounds(self, name: str, coord: tuple[int, int]) -> None:
        """Raise ValueError if coord is outside the grid."""
        coord_x, coord_y = coord
        if not 0 <= coord_x < self.width:
            msg = f"{name}'s x must be between 0 and {self.width - 1}"
            raise ValueError(msg)
        if not 0 <= coord_y < self.height:
            msg = f"{name}'s y must be between 0 and {self.height - 1}"
            raise ValueError(msg)

    def _validate(self) -> None:
        """Raise ValueError if the constructor arguments are inconsistent."""
        if self.width <= 0:
            msg = "Width must be greater than 0"
            raise ValueError(msg)
        if self.height <= 0:
            msg = "Height must be greater than 0"
            raise ValueError(msg)
        self._check_bounds("Entry", self.entry)
        self._check_bounds("Exit", self.exit)
        if self.entry == self.exit:
            msg = "Entry and Exit coordinates must be different"
            raise ValueError(msg)

    def _open_directions(self, x: int, y: int) -> list[walls.Direction]:
        """Return the directions in which the wall of (x, y) is open."""
        open_walls: list[walls.Direction] = []
        cell = self.grid[y][x]
        for direction in walls.DIRECTIONS:
            if direction.wall not in cell:
                open_walls.append(direction)
        return open_walls

    def _dead_ends(self) -> list[tuple[int, int]]:
        """Return the cells with exactly one open wall, row by row."""
        dead_ends: list[tuple[int, int]] = []
        for y in range(self.height):
            for x in range(self.width):
                if len(self._open_directions(x, y)) == 1:
                    dead_ends.append((x, y))
        return dead_ends

    def _closed_walls_in_block(self, bx: int, by: int) -> int:
        """Count the closed inner walls of the 3x3 block at (bx, by).

        (bx, by) is the top-left cell of the block, which must be fully
        inside the grid: 0 <= bx <= width - 3 and 0 <= by <= height - 3.
        Only the 12 walls between cells of the block are counted, not
        the walls on its border.
        """
        walls_count = 0
        for row in range(3):
            for col in range(3):
                cell = self.grid[by + row][bx + col]
                if (col < 2 and walls.Wall.E in cell):
                    walls_count += 1
                if (row < 2 and walls.Wall.S in cell):
                    walls_count += 1
        return walls_count

    def _creates_open_3x3(self, x: int, y: int, d: walls.Direction) -> bool:
        """Return True if opening wall d of (x, y) makes an open 3x3 area.

        Only the 3x3 blocks that contain both (x, y) and its neighbour in
        direction d are checked, because they are the only blocks that
        have this wall inside them. The wall is expected to be closed.
        """
        nx = x + d.dx
        ny = y + d.dy
        for by in range(y - 2, y + 1):
            for bx in range(x - 2, x + 1):
                if not (0 <= bx <= self.width - 3
                        and 0 <= by <= self.height - 3):
                    continue
                if not (bx <= nx <= bx + 2 and by <= ny <= by + 2):
                    continue
                if self._closed_walls_in_block(bx, by) == 1:
                    return True
        return False

    def _braid(self) -> None:
        """Open one extra wall in each dead end, when a valid one exists.

        A wall can be opened if its neighbour is inside the grid, is not
        part of the 42 pattern, and opening it creates no open 3x3 area.
        Cells that stopped being dead ends along the way are skipped.
        """
        for (x, y) in self._dead_ends():
            opened = self._open_directions(x, y)
            if len(opened) != 1:
                continue
            candidates: list[walls.Direction] = []
            for d in walls.DIRECTIONS:
                if d in opened:
                    continue
                nx, ny = x + d.dx, y + d.dy
                if not self._in_grid(nx, ny):
                    continue
                if (nx, ny) in self.pattern_cells:
                    continue
                if self._creates_open_3x3(x, y, d):
                    continue
                candidates.append(d)
            if candidates:
                self._open_wall(x, y, self._rng.choice(candidates))

    def _count_loops(self) -> int:
        """Return the number of independent loops of the maze.

        Uses open walls - cells + 1, where the cells of the 42 pattern
        are left out because they are not part of the maze.
        """
        total = 0
        for y in range(self.height):
            for x in range(self.width):
                total += len(self._open_directions(x, y))
        open_walls = total // 2
        cells = self.width * self.height - len(self.pattern_cells)
        return open_walls - cells + 1

    def _ensure_loops(self, minimum: int = 2) -> None:
        """Open extra walls until the maze has at least `minimum` loops.

        Raises:
            ValueError: If no wall can be opened while loops are missing,
                which only happens on grids too small for this mode.
        """
        east_south = [d for d in walls.DIRECTIONS
                      if d.wall in (walls.Wall.E, walls.Wall.S)]
        while self._count_loops() < minimum:
            candidates: list[tuple[int, int, walls.Direction]] = []
            for y in range(self.height):
                for x in range(self.width):
                    if (x, y) in self.pattern_cells:
                        continue
                    for d in east_south:
                        if d.wall not in self.grid[y][x]:
                            continue
                        nx, ny = x + d.dx, y + d.dy
                        if not self._in_grid(nx, ny):
                            continue
                        if (nx, ny) in self.pattern_cells:
                            continue
                        if self._creates_open_3x3(x, y, d):
                            continue
                        candidates.append((x, y, d))
            if not candidates:
                msg = (f"a {self.width}x{self.height} grid is too small for "
                       f"{minimum} loops in non-perfect mode")
                raise ValueError(msg)
            x, y, d = self._rng.choice(candidates)
            self._open_wall(x, y, d)

    def _carve(self) -> None:
        """Carve a perfect maze with a randomised depth-first search.

        Starts at the entry and never enters a visited cell, so the 42
        pattern (visited from the start) stays fully closed.
        """
        stack: list[tuple[int, int]] = [self.entry]
        self.visited.add(self.entry)
        while stack:
            top_x, top_y = stack[-1]
            neighbours = self._neighbours(top_x, top_y)
            not_visited: list[tuple[int, int, walls.Direction]] = []
            for cell in neighbours:
                x, y, _ = cell
                if (x, y) not in self.visited:
                    not_visited.append(cell)
            if not_visited:
                next_visit = self._rng.choice(not_visited)
                x, y, direction = next_visit
                self._open_wall(top_x, top_y, direction)
                stack.append((x, y))
                self.visited.add((x, y))
            else:
                stack.pop()

    def generate(self) -> None:
        """Build a new maze, reproducible from the seed.

        Each call gives a different maze. Afterwards ``grid``,
        ``solution`` and ``solution_letters`` describe the new maze.

        Raises:
            ValueError: In Pac-Man mode, if the grid is too small to
                have two loops.
        """
        self._reset()
        self._carve()
        if not self.perfect:
            self._braid()
            self._ensure_loops()
        self.solution = solver.shortest_path(self.grid, self.entry, self.exit)
