"""Interactive MLX window that shows a maze and its solution."""
import os
from collections.abc import Callable
from typing import Final

from mlx import Mlx

from mazegen import MazeGenerator, Wall
from render import colors
from render.canvas import Canvas

KEY_ESCAPE: Final = 65307
KEY_R: Final = 114
KEY_P: Final = 112
KEY_C: Final = 99
KEY_4: Final = 52
EVENT_CLOSE: Final = 33

INFO_HEIGHT: Final = 30
CHAR_WIDTH: Final = 10
MAX_CELL: Final = 40
MIN_CELL: Final = 4
SCREEN_MARGIN: Final = 120

HELP_TEXT: Final = ("R: new maze   P: path   C: wall colour   "
                    "4: 42 colour   ESC: quit")


class RenderError(Exception):
    """Raised when the graphical display cannot be opened."""


def display_available() -> bool:
    """Return True if a graphical display seems reachable.

    mlx_init() crashes the whole program (segmentation fault) when there
    is no display, so this must be checked before calling it.
    """
    if os.environ.get("WAYLAND_DISPLAY"):
        return True
    display = os.environ.get("DISPLAY", "")
    if not display:
        return False
    host, _, screen = display.rpartition(":")
    if host not in ("", "unix"):
        return True
    number = screen.split(".")[0]
    return os.path.exists(f"/tmp/.X11-unix/X{number}")


def to_string_color(color: int) -> int:
    """Swap red and blue, because mlx_string_put reads them swapped."""
    red = (color >> 16) & 0xFF
    blue = color & 0xFF
    return (color & 0xFF00FF00) | (blue << 16) | red


class MazeRenderer:
    """A window showing a maze, with keys to interact with it."""

    def __init__(self, gen: MazeGenerator,
                 on_new_maze: Callable[[], None] | None = None) -> None:
        """Open the window for an already generated maze.

        Args:
            gen: The generator; generate() must already have been called.
            on_new_maze: Called after each new maze, e.g. to rewrite
                the output file.

        Raises:
            RenderError: If the display cannot be opened.
        """
        self.gen = gen
        self.on_new_maze = on_new_maze
        self.show_path = True
        self.wall_color = 0
        self.color_pattern = True

        if not display_available():
            raise RenderError("no graphical display found (is DISPLAY set?)")
        try:
            self.mlx = Mlx()
        except OSError as e:
            raise RenderError(f"cannot load the MLX library: {e}") from e
        self.mlx_ptr = self.mlx.mlx_init()
        if not self.mlx_ptr:
            raise RenderError("cannot open the graphical display")
        self.cell = self._cell_size()
        self.thick = max(1, self.cell // 8)
        maze_width = gen.width * self.cell + self.thick
        text_width = len(HELP_TEXT) * CHAR_WIDTH + 16
        width = max(maze_width, text_width)
        self.origin_x = (width - maze_width) // 2
        height = gen.height * self.cell + self.thick + INFO_HEIGHT
        self.win = self.mlx.mlx_new_window(self.mlx_ptr, width, height,
                                           "A-Maze-ing")
        self.canvas = Canvas(self.mlx, self.mlx_ptr, width, height)

    def _cell_size(self) -> int:
        """Return the largest cell size that fits the screen."""
        ret, screen_w, screen_h = self.mlx.mlx_get_screen_size(self.mlx_ptr)
        if ret != 0:
            screen_w, screen_h = 1280, 800
        fit_w = (screen_w - SCREEN_MARGIN) // self.gen.width
        fit_h = (screen_h - SCREEN_MARGIN - INFO_HEIGHT) // self.gen.height
        return max(MIN_CELL, min(MAX_CELL, fit_w, fit_h))

    # ---- drawing -------------------------------------------------------

    def _fill_cell(self, x: int, y: int, color: int, margin: int) -> None:
        """Paint the inside of cell (x, y), leaving margin pixels free."""
        left = self.origin_x + x * self.cell + self.thick + margin
        top = y * self.cell + self.thick + margin
        size = self.cell - self.thick - 2 * margin
        self.canvas.fill_rect(left, top, size, size, color)

    def _draw_walls(self, x: int, y: int, cell: int, color: int) -> None:
        """Draw the closed walls of cell (x, y)."""
        c, t = self.cell, self.thick
        left, top = self.origin_x + x * c, y * c
        if cell & Wall.N:
            self.canvas.fill_rect(left, top, c + t, t, color)
        if cell & Wall.S:
            self.canvas.fill_rect(left, top + c, c + t, t, color)
        if cell & Wall.W:
            self.canvas.fill_rect(left, top, t, c + t, color)
        if cell & Wall.E:
            self.canvas.fill_rect(left + c, top, t, c + t, color)

    def _draw_path(self) -> None:
        """Draw the solution as a line through the centres of its cells."""
        c, t = self.cell, self.thick
        width = max(2, c // 4)
        offset = t + (c - t - width) // 2
        cells = self.gen.solution
        for (x, y), (nx, ny) in zip(cells, cells[1:]):
            left = self.origin_x + min(x, nx) * c + offset
            top = min(y, ny) * c + offset
            self.canvas.fill_rect(left, top,
                                  abs(nx - x) * c + width,
                                  abs(ny - y) * c + width, colors.PATH)

    def draw(self) -> None:
        """Draw the whole maze into the canvas and show it."""
        self.mlx.mlx_sync(self.mlx_ptr, Mlx.SYNC_IMAGE_WRITABLE,
                          self.canvas.img)
        self.canvas.clear(colors.BACKGROUND)
        if self.color_pattern:
            for x, y in self.gen.pattern_cells:
                self._fill_cell(x, y, colors.PATTERN, 0)
        if self.show_path:
            self._draw_path()
        margin = self.cell // 5
        self._fill_cell(*self.gen.entry, colors.ENTRY, margin)
        self._fill_cell(*self.gen.exit, colors.EXIT, margin)
        wall = colors.WALL_COLORS[self.wall_color]
        for y, row in enumerate(self.gen.grid):
            for x, cell in enumerate(row):
                self._draw_walls(x, y, cell, wall)
        self.mlx.mlx_put_image_to_window(self.mlx_ptr, self.win,
                                         self.canvas.img, 0, 0)
        self.mlx.mlx_string_put(self.mlx_ptr, self.win, 8,
                                self.canvas.height - INFO_HEIGHT + 8,
                                to_string_color(0xFFFFFFFF), HELP_TEXT)

    # ---- events --------------------------------------------------------

    def _new_maze(self) -> None:
        """Generate a new maze with the same settings."""
        try:
            self.gen.generate()
        except ValueError as e:
            print(f"error: {e}")
            return
        if self.on_new_maze is not None:
            self.on_new_maze()

    def _on_key(self, keycode: int, _param: object) -> None:
        """Handle a key release."""
        if keycode == KEY_ESCAPE:
            self.mlx.mlx_loop_exit(self.mlx_ptr)
            return
        if keycode == KEY_R:
            self._new_maze()
        elif keycode == KEY_P:
            self.show_path = not self.show_path
        elif keycode == KEY_C:
            self.wall_color = (self.wall_color + 1) % len(colors.WALL_COLORS)
        elif keycode == KEY_4:
            self.color_pattern = not self.color_pattern
        else:
            return
        self.draw()

    def _on_close(self, _param: object) -> None:
        """Handle the window's close button."""
        self.mlx.mlx_loop_exit(self.mlx_ptr)

    def run(self) -> None:
        """Show the window and wait for events until the user quits."""
        self.draw()
        self.mlx.mlx_key_hook(self.win, self._on_key, None)
        self.mlx.mlx_hook(self.win, EVENT_CLOSE, 0, self._on_close, None)
        self.mlx.mlx_loop(self.mlx_ptr)
        self.close()

    def close(self) -> None:
        """Free the image, the window and the MLX connection."""
        self.mlx.mlx_destroy_image(self.mlx_ptr, self.canvas.img)
        self.mlx.mlx_destroy_window(self.mlx_ptr, self.win)
        self.mlx.mlx_release(self.mlx_ptr)
