import random
import mazegen.walls as walls
import mazegen.solver as solver
import mazegen.pattern as pattern


class MazeGenerator:
    """Create a random generator of a maze"""
    def __init__(self,
                 width: int,
                 height: int,
                 entry: tuple[int, int],
                 exit_: tuple[int, int],
                 perfect: bool = True,
                 seed: int | None = None
                 ) -> None:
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
        return solver.path_to_letters(self.solution)

    def _forbidden_cells(self) -> set[tuple[int, int]]:
        forbidden = {self.entry, self.exit}
        if not self.perfect:
            cx = self.width // 2
            cy = self.height // 2
            forbidden.add((cx, cy))
        return forbidden

    def _reset(self) -> None:
        self.grid = [[walls.ALL_WALLS] * self.width
                     for _ in range(self.height)]
        self.visited: set[tuple[int, int]] = set(self.pattern_cells)
        self.solution: list[tuple[int, int]] = []

    def _in_grid(self, x: int, y: int) -> bool:
        """Return True if (x, y) is inside the grid"""
        return 0 <= x < self.width and 0 <= y < self.height

    def _neighbours(self,
                    x: int,
                    y: int
                    ) -> list[tuple[int, int, walls.Direction]]:
        """Return the in-grid neighbours of (x, y) each with its direction"""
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
        """Remove the wall between (x, y) and its
        neighbour in direction d."""
        nx = x + d.dx
        ny = y + d.dy
        if not self._in_grid(nx, ny):
            t = f"Can't open Wall {d.letter} of cell ({x}, {y}): no neighbour"
            raise ValueError(t)
        self.grid[y][x] = self.grid[y][x] & ~d.wall
        self.grid[ny][nx] = self.grid[ny][nx] & ~d.opposite

    def _check_bounds(self, name: str, coord: tuple[int, int]) -> None:
        """Check if the coordinates are between the valid bonderies"""
        coord_x, coord_y = coord
        if not 0 <= coord_x < self.width:
            msg = f"{name}'s x must be between 0 and {self.width - 1}"
            raise ValueError(msg)
        if not 0 <= coord_y < self.height:
            msg = f"{name}'s y must be between 0 and {self.height - 1}"
            raise ValueError(msg)

    def _validate(self) -> None:
        """Validate the class' attributes"""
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
        open_walls: list[walls.Direction] = []
        cell = self.grid[y][x]
        for direction in walls.DIRECTIONS:
            if direction.wall not in cell:
                open_walls.append(direction)
        return open_walls

    def _dead_ends(self) -> list[tuple[int, int]]:
        dead_ends: list[tuple[int, int]] = []
        for y in range(self.height):
            for x in range(self.width):
                if len(self._open_directions(x, y)) == 1:
                    dead_ends.append((x, y))
        return dead_ends

    def _carve(self) -> None:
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
        self._reset()
        self._carve()
        self.solution = solver.shortest_path(self.grid, self.entry, self.exit)
