"""An off-screen MLX image that can be filled with rectangles."""
from typing import Any


class Canvas:
    """An MLX image the size of the window, drawn with rectangles.

    Everything is drawn here first and sent to the window in one call,
    so the user never sees a half-drawn maze.
    """

    def __init__(self, mlx: Any, mlx_ptr: Any,
                 width: int, height: int) -> None:
        """Create the image.

        Args:
            mlx: The Mlx object.
            mlx_ptr: The pointer returned by mlx_init().
            width: Width of the image in pixels.
            height: Height of the image in pixels.
        """
        self.mlx = mlx
        self.mlx_ptr = mlx_ptr
        self.width = width
        self.height = height
        self.img = mlx.mlx_new_image(mlx_ptr, width, height)
        data, _, size_line, _ = mlx.mlx_get_data_addr(self.img)
        self.data: memoryview = data
        self.size_line: int = size_line

    def fill_rect(self, x: int, y: int, w: int, h: int, color: int) -> None:
        """Paint a w x h rectangle whose top-left corner is (x, y).

        The parts outside the image are cut off, so callers do not need
        to check the edges.

        Args:
            x: Left edge, in pixels.
            y: Top edge, in pixels.
            w: Width, in pixels.
            h: Height, in pixels.
            color: Colour as 0xAARRGGBB.
        """
        x0, y0 = max(x, 0), max(y, 0)
        x1, y1 = min(x + w, self.width), min(y + h, self.height)
        if x0 >= x1 or y0 >= y1:
            return
        row = color.to_bytes(4, "little") * (x1 - x0)
        for row_y in range(y0, y1):
            start = row_y * self.size_line + x0 * 4
            self.data[start:start + len(row)] = row

    def clear(self, color: int) -> None:
        """Paint the whole image with one colour."""
        self.fill_rect(0, 0, self.width, self.height, color)
