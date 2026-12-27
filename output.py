"""Write a maze to its output file in the subject's hexadecimal format."""
from collections.abc import Sequence


class OutputError(Exception):
    """Raised when the output file cannot be written."""


def format_row(row: Sequence[int]) -> str:
    """Return one row of the grid as hexadecimal digits, one per cell."""
    return "".join(format(cell, "x") for cell in row)


def format_output(grid: Sequence[Sequence[int]],
                  entry: tuple[int, int],
                  exit_: tuple[int, int],
                  path: str) -> str:
    """Build the full text of the output file.

    Args:
        grid: Maze as rows of 4-bit wall masks, indexed grid[y][x].
        entry: (x, y) of the entry cell.
        exit_: (x, y) of the exit cell.
        path: Shortest path from entry to exit as N/E/S/W letters.

    Returns:
        One line of hexadecimal digits per row of the grid, an empty
        line, the entry and the exit as "x,y", and the path. Every
        line, the last one included, ends with a newline.
    """
    output = [format_row(row) for row in grid]
    output.append("")
    entry_x, entry_y = entry
    exit_x, exit_y = exit_
    output.append(f"{entry_x},{entry_y}")
    output.append(f"{exit_x},{exit_y}")
    output.append(path)
    return "\n".join(output) + "\n"


def write_output(file_name: str, text: str) -> None:
    """Write text to file_name, replacing any previous content.

    Args:
        file_name: Path of the output file.
        text: Content to write, usually built by format_output.

    Raises:
        OutputError: If the file cannot be written.
    """
    try:
        with open(file_name, "w", encoding="utf-8", newline="\n") as file:
            file.write(text)
    except OSError as e:
        raise OutputError(f"cannot write '{file_name}': {e.strerror}") from e
