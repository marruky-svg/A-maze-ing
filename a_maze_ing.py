"""Entry point: read a config file, generate the maze and write it out.

Usage:
    python3 a_maze_ing.py <config_file>

Exit codes:
    0: the maze was generated, written and shown.
    2: bad usage, invalid config, impossible maze, unwritable output
       or no graphical display.
"""
import sys

from config.model import ConfigError
from config.parser import parse_config
from mazegen.generator import MazeGenerator
from output import OutputError, format_output, write_output
from render.renderer import MazeRenderer, RenderError

EXIT_OK = 0
EXIT_ERROR = 2


def error(message: str) -> int:
    """Print message to stderr and return the error exit code."""
    print(f"error: {message}", file=sys.stderr)
    return EXIT_ERROR


def save_maze(gen: MazeGenerator, file_name: str) -> None:
    """Write the current maze of gen to file_name.

    Raises:
        OutputError: If the file cannot be written.
    """
    text = format_output(gen.grid, gen.entry, gen.exit,
                         gen.solution_letters)
    write_output(file_name, text)


def main(argv: list[str]) -> int:
    """Run the program and return its exit code.

    Args:
        argv: Command-line arguments; argv[1] is the config file.

    Returns:
        EXIT_OK on success, EXIT_ERROR on any expected failure.
    """
    if len(argv) != 2:
        print(f"usage: python3 {argv[0]} <config_file>", file=sys.stderr)
        return EXIT_ERROR

    try:
        config = parse_config(argv[1])
    except ConfigError as e:
        return error(str(e))

    gen = MazeGenerator(config.width, config.height,
                        config.entry_coord, config.exit_coord,
                        config.perfect, config.seed)
    try:
        gen.generate()
    except ValueError as e:
        return error(str(e))

    if not gen.pattern_cells:
        print("warning: the maze is too small for the 42 pattern, "
              "so it was omitted", file=sys.stderr)

    try:
        save_maze(gen, config.output_file)
    except OutputError as e:
        return error(str(e))

    def on_new_maze() -> None:
        """Rewrite the output file; report a failure without exiting."""
        try:
            save_maze(gen, config.output_file)
        except OutputError as e:
            error(str(e))

    try:
        renderer = MazeRenderer(gen, on_new_maze)
    except RenderError as e:
        return error(str(e))
    renderer.run()
    return EXIT_OK


if __name__ == "__main__":
    sys.exit(main(sys.argv))
