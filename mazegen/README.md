# mazegen

A reusable maze generator. It builds a maze on a grid with an iterative
depth-first search, draws a "42" pattern of fully closed cells in the
middle when the grid is big enough, and finds the shortest path from the
entry to the exit with a breadth-first search.

## Install

```bash
pip install mazegen-1.0.0-py3-none-any.whl
```

## Basic example

```python
from mazegen import MazeGenerator

gen = MazeGenerator(20, 15, entry=(0, 0), exit_=(19, 14))
gen.generate()
print(gen.solution_letters)   # e.g. "EESSWS..."
```

## Parameters

```python
MazeGenerator(width, height, entry, exit_, perfect=True, seed=None)
```

- `width`, `height`: size of the grid, in cells.
- `entry`, `exit_`: `(x, y)` of the entry and the exit; `(0, 0)` is the
  top-left cell.
- `perfect`: `True` for a perfect maze (exactly one path between any two
  cells). `False` opens extra walls to create loops (Pac-Man mode).
- `seed`: the same seed always gives the same mazes; `None` picks a
  random one. Calling `generate()` again gives a new maze.

A `ValueError` is raised for invalid sizes or coordinates, and by
`generate()` when the grid is too small for Pac-Man mode.

## Accessing the result

- `gen.grid[y][x]`: the walls of cell `(x, y)` as a 4-bit mask. Use
  `Wall` to read it: `gen.grid[y][x] & Wall.N` is non-zero when the
  north wall is closed (`N=1`, `E=2`, `S=4`, `W=8`).
- `gen.solution`: the shortest path as a list of `(x, y)` cells, from
  the entry to the exit.
- `gen.solution_letters`: the same path as `N`/`E`/`S`/`W` letters.
- `gen.pattern_cells`: the cells of the "42" pattern; empty when the
  grid is too small for it.

```python
from mazegen import MazeGenerator, Wall

gen = MazeGenerator(10, 8, (0, 0), (9, 7), perfect=False, seed=42)
gen.generate()
north_closed = bool(gen.grid[0][0] & Wall.N)
```
