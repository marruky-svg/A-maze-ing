*This project has been created as part of the 42 curriculum by elsouza, gbaccell.*

# A-Maze-ing

## Description

A-Maze-ing generates a random maze from a configuration file, writes it
to an output file in a hexadecimal wall format, and shows it in a
MiniLibX (MLX) window where the user can interact with it.

- Every maze has a visible **"42"** in the middle, drawn with fully
  closed cells, when the grid is big enough (at least 9x7).
- With `PERFECT=True` the maze is **perfect**: exactly one path between
  any two cells, so no loops.
- With `PERFECT=False` (the default) the maze is a **Pac-Man board**:
  extra walls are opened so that there are several routes, at least two
  loops and almost no dead ends, and never an open 3x3 area.
- The **shortest path** from the entry to the exit is computed and
  written to the output file.

The generator itself is a reusable Python package, `mazegen`, that can
be installed with pip and used in other projects.

## Instructions

Requirements: Python 3.10 or newer, and Linux (the MLX library provided
by 42 is compiled for Linux, so the window does not open on macOS).

```bash
make install     # create .venv and install flake8, mypy, build, pytest and the MLX
make run         # run with config.txt
make run CONFIG=other.txt
make debug       # run inside pdb
make lint        # flake8 + mypy with the flags required by the subject
make lint-strict # flake8 + mypy --strict
make build       # build the mazegen package and copy the .whl to the root
make clean       # remove caches and build files
make fclean      # clean, and also remove .venv
```

Or directly: `python3 a_maze_ing.py config.txt`.

### Keys in the window

| Key | Action |
|-----|--------|
| `R` | generate a new maze (the output file is rewritten) |
| `P` | show / hide the shortest path |
| `C` | change the wall colour |
| `4` | show / hide the colour of the "42" |
| `Esc` or the window's close button | quit |

### Exit codes

- `0`: the maze was generated, written and shown.
- `2`: bad usage, invalid config, impossible maze, unwritable output
  file, or no graphical display. An error message is printed to stderr.

The output file is written before the window opens, so it exists even
when there is no display.

## Configuration file

One `KEY=VALUE` pair per line. Empty lines and lines starting with `#`
are ignored, and spaces around the key and the value are removed.

| Key | Required | Format | Example |
|-----|----------|--------|---------|
| `WIDTH` | yes | integer > 0 | `WIDTH=20` |
| `HEIGHT` | yes | integer > 0 | `HEIGHT=15` |
| `ENTRY` | yes | `x,y`, inside the grid | `ENTRY=0,0` |
| `EXIT` | yes | `x,y`, inside the grid, different from `ENTRY` | `EXIT=19,14` |
| `OUTPUT_FILE` | yes | file path | `OUTPUT_FILE=maze.txt` |
| `PERFECT` | no, default `False` | `True` or `False`, any letter case | `PERFECT=True` |
| `SEED` | no, default random | integer | `SEED=42` |

`(0, 0)` is the top-left cell. A config is rejected with a message that
names the line and the problem if a line is not `KEY=VALUE`, a value is
empty, a key is unknown or repeated, a required key is missing, a value
has the wrong type, or the coordinates are outside the grid.

The subject lists `PERFECT` among the mandatory keys, but also calls the
non-perfect mode "the default". We chose to make the key optional, with
`False` when it is missing; a file that includes it works as expected.

Example:

```
WIDTH=20
HEIGHT=15
ENTRY=0,0
EXIT=19,14
OUTPUT_FILE=maze.txt
PERFECT=True
```

### Output file

One line per row of the grid, one lowercase hexadecimal digit per cell.
Each digit is a 4-bit mask of the closed walls: `1` = north, `2` = east,
`4` = south, `8` = west (bit set = wall closed). Then an empty line, the
entry as `x,y`, the exit as `x,y`, and the shortest path as `N`/`E`/`S`/`W`
letters. Every line ends with a newline.

## Maze generation algorithm

We use a **depth-first search with an explicit stack** (the "recursive
backtracker"):

1. Start at the entry with every wall closed, and mark it as visited.
2. Look at the unvisited neighbours of the cell on top of the stack.
   If there is one, pick it at random, open the wall between the two
   cells and push it onto the stack. If there is none, pop the stack.
3. Stop when the stack is empty.

The cells of the "42" are marked as visited before the search starts,
so the search never enters them and they stay fully closed.

The result is a spanning tree of the grid: every cell is reachable and
there is exactly one path between any two cells, so the maze is perfect.
For Pac-Man mode, a second pass ("braiding") opens one extra wall in each
dead end, and then more walls are opened if there are still fewer than
two loops. A wall is only opened if it does not lead into the "42" and
does not create an open 3x3 area. Grids too small for two loops (such as
2x2) are rejected.

The shortest path is found with a **breadth-first search**, which gives
the shortest path because it visits cells in order of distance from the
entry.

### Why this algorithm

- It is simple to write and to explain, and it builds a perfect maze
  directly, which the subject requires for `PERFECT=True`.
- The explicit stack avoids Python's recursion limit, which a recursive
  version reaches on large mazes.
- It makes long, winding corridors with few branches, which look good on
  screen and are easy to braid into a Pac-Man board.
- It makes it easy to keep the "42" closed: its cells just start as
  visited.

The trade-off is that DFS mazes have a recognisable style (long
corridors, few short branches); algorithms like Prim's or Kruskal's give
more branches but are harder to explain.

## Reusable code

The `mazegen` package (folder `mazegen/`) is independent from the rest
of the program: it does not import anything from the config, the output
file or the MLX code. It is built into `mazegen-1.0.0-py3-none-any.whl`
at the root of the repository (`make build`), and installed with:

```bash
pip install mazegen-1.0.0-py3-none-any.whl
```

```python
from mazegen import MazeGenerator, Wall

gen = MazeGenerator(20, 15, entry=(0, 0), exit_=(19, 14),
                    perfect=False, seed=42)
gen.generate()

gen.grid[y][x]          # walls of cell (x, y) as a 4-bit mask
gen.grid[0][0] & Wall.N # non-zero if the north wall of (0, 0) is closed
gen.solution            # shortest path as a list of (x, y) cells
gen.solution_letters    # the same path as N/E/S/W letters
gen.pattern_cells       # cells of the "42" (empty if the grid is too small)
gen.generate()          # call again for a new maze
```

Parameters: `width`, `height` (size in cells), `entry`, `exit_` (`(x, y)`
cells), `perfect` (default `True` in the library) and `seed` (same seed,
same mazes; `None` for random). Invalid arguments raise `ValueError`.
More details are in `mazegen/README.md`, which is included in the
package. The package is released under the MIT license (`LICENSE.md`).

## Team and project management

### Roles

We decided that **each of us would build a complete version of the
project alone**, so that both of us understand every part, and then
merge the two versions, keeping the best parts of each.

- **elsouza**: TODO
- **gbaccell**: TODO

### Planning

The planned order was: config parser, then the generator (DFS, solver,
"42" pattern, Pac-Man mode), then the output file, the Makefile and the
package, then the MLX display, and finally the merge and the README.

How it went (from the git history of elsouza's version):

- 17 Dec: config parser finished.
- 26 Dec: perfect maze generator (DFS and BFS), then the "42" pattern
  and the Pac-Man mode, with docstrings.
- 27 Dec: output file, Makefile, license, package and MLX display.

TODO: how the plan changed, and how the merge went.

### What worked well and what could be improved

TODO

### Tools

- Git, VS Code, Python 3 with `venv`.
- `flake8` and `mypy` for linting and type checking, `pytest` for the
  tests of the generator.
- `maze_analyzer.py`, a script that checks an output file (wall
  coherence, connectivity, loops, dead ends, Pac-Man rules).
- MiniLibX (Python wrapper provided by 42) for the window.
- Claude (AI), see below.

## Resources

- Jamis Buck, *Mazes for Programmers* (Pragmatic Bookshelf, 2015) —
  maze algorithms and the cell/wall model.
- Wikipedia, "Maze generation algorithm" and "Maze-solving algorithm".
- Wikipedia, "Spanning tree", "Depth-first search", "Breadth-first search".
- Python documentation: `enum.IntFlag`, `dataclasses`, `collections.deque`,
  `random.Random`, `pdb`, `venv`.
- Python Packaging User Guide, "Packaging Python Projects":
  https://packaging.python.org/en/latest/tutorials/packaging-projects/
- MiniLibX documentation (man pages and `mlx.h` shipped with the MLX
  package).
- choosealicense.com — to choose the license.

### How AI was used

We used Claude (Anthropic) as a tutor and reviewer, mostly in the
version of elsouza:

- **Learning**: explanations of graph theory (spanning trees, DFS, BFS),
  `IntFlag`, dataclasses, pytest, Makefiles, virtual environments,
  Python packaging, licenses and how the MLX works, before writing the
  code.
- **Review**: the parser, the config model, the generator, the solver,
  the "42" placement and the output file were written by elsouza and
  reviewed by the AI, which pointed out bugs and design problems that
  were then fixed by hand.
- **Code written with the AI** (read, tested and understood before being
  kept): the unit tests in `tests/`, the 3x3 check and the loop
  guarantee of the Pac-Man mode (`_creates_open_3x3`, `_count_loops`,
  `_ensure_loops`), the docstrings, the main program `a_maze_ing.py`,
  the Makefile, `pyproject.toml`, the MLX display in `render/`, and the
  first version of the READMEs.
- **Testing**: the AI checked generated mazes with `maze_analyzer.py`
  and ran the MLX window on a virtual display to find display bugs
  (colour byte order in `mlx_string_put`, the alpha byte, and a crash of
  `mlx_init()` when there is no display).

TODO (gbaccell): how AI was used in your version.
