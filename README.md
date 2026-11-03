*This project has been created as part of the 42 curriculum by metaskin, ttezcan.*

# A-Maze-ing

## Description

A-Maze-ing is a Python maze generator. It reads a `KEY=VALUE` configuration file, generates a reproducible maze from a seed, writes it to a file using one hexadecimal digit per cell, and displays it in the terminal with an interactive menu.

Two generation modes are supported:

- `PERFECT=True`: a perfect maze, with exactly one path between any two corridor cells (a spanning tree).
- `PERFECT=False`: a Pac-Man-like playable board, fully connected, with at least two independent loops, open corners and centre, and very few dead ends.

In both modes the maze has closed external borders, coherent shared walls, no 3x3 open area, and a visible "42" drawn with fully closed cells when the maze is large enough (the pattern needs at least 7x5 cells; when it does not fit, a message is printed). The generation logic lives in a reusable, pip-installable module named `mazegen`.

## Instructions

- Python 3.10 or later
- `venv` and `pip`

Create a virtual environment and install the editable `mazegen` package plus development tools:

```bash
make install
```

The virtual environment is created with `python3.11` when it is available, otherwise with `python3`. To use a specific interpreter, pass it with `PY`:

```bash
make install PY=python3.11
```

Run the required entry point directly or through the Makefile:

```bash
python3 a_maze_ing.py config.txt
make run
```

Other project commands are:

```bash
make debug        # run under pdb
make lint         # flake8 and mandatory mypy checks
make lint-strict  # flake8 and mypy --strict
make build        # rebuild the mazegen wheel and sdist into dist/
make clean        # remove caches, build directories and maze.txt (not the root packages)
```

Every command except `make help` and `make clean` creates `.venv` and installs the dependencies automatically if this has not been done yet, so after cloning the repository `make run` alone is enough.

In an interactive terminal, use `P` to show/hide the shortest path, `R` to regenerate with a new seed, `C` to change wall colour, and `Q` to quit.

## Configuration

The configuration file contains one `KEY=VALUE` pair per line. Empty lines and lines starting with `#` are ignored, and whitespace around keys and values is trimmed. Keys and the `PERFECT` value are case-insensitive (`width=20`, `perfect=true`); `OUTPUT_FILE` values keep their case. Duplicate keys are rejected (also `width` and `WIDTH`), unknown keys are ignored.

| Key           | Required | Format                       | Example                |
|---------------|----------|------------------------------|------------------------|
| `WIDTH`       | yes      | integer from 1 to 1000       | `WIDTH=20`             |
| `HEIGHT`      | yes      | integer from 1 to 1000       | `HEIGHT=15`            |
| `ENTRY`       | yes      | `x,y`, inside the maze       | `ENTRY=0,0`            |
| `EXIT`        | yes      | `x,y`, inside, not `ENTRY`   | `EXIT=19,14`           |
| `OUTPUT_FILE` | yes      | non-empty file path          | `OUTPUT_FILE=maze.txt` |
| `PERFECT`     | yes      | `True` or `False`, any case  | `PERFECT=False`        |
| `SEED`        | no       | integer; random when omitted | `SEED=42`              |

When `SEED` is omitted, a random seed is chosen and shown under the maze, so it can be copied into `SEED=` to replay the same maze.

With `PERFECT=False`, the dimensions must allow at least two loops, i.e. `(WIDTH - 1) * (HEIGHT - 1) >= 2`. Any invalid value prints a clear `Error: ...` message on stderr and exits with status `1`. Pressing `Ctrl+C` stops the program with a short message instead of a traceback.

The default configuration is `config.txt`.

## Output file

Each cell is written as one hexadecimal digit whose bits encode the closed walls: bit 0 = North, bit 1 = East, bit 2 = South, bit 3 = West. Cells are written row by row, one row per line. After an empty line come the entry coordinates, the exit coordinates and the shortest path from entry to exit as a sequence of `N`, `E`, `S`, `W`. Every line ends with `\n`.

## Algorithms and representation

- **Perfect maze**: iterative recursive backtracker (randomized depth-first search). The cells of the "42" pattern are marked as visited beforehand, so they stay fully closed and the DFS builds a spanning tree over all remaining cells.
- **Playable board** (`PERFECT=False`): the same DFS maze is then *braided*: every dead end opens one of its closed walls towards a non-"42" neighbour. If fewer than two independent loops exist afterwards, random interior walls are opened, rejecting any opening that would create a 3x3 open area.
- **"42" pattern**: a 7x5 shape placed as close to the centre as possible, avoiding the entry, the exit (and in playable mode the four corners and the centre) and never disconnecting the remaining corridors. On smaller mazes it is omitted and a message is printed.
- **Shortest path**: breadth-first search from entry to exit.

**Why this algorithm?** The recursive backtracker is simple to implement iteratively, is fully reproducible with a seeded `random.Random`, naturally produces a perfect maze (a spanning tree, so no 3x3 open area is possible), and gives long winding corridors. Braiding a perfect maze is a simple and controllable way to remove dead ends and add loops for the playable mode while keeping full connectivity.

## Visual representation

The maze is drawn in the terminal with ASCII characters: `E` is the entry, `X` the exit, `...` the shortest path and `###` the closed "42" cells. In an interactive terminal the following commands are available:

| Key | Action                                                         |
|-----|----------------------------------------------------------------|
| `P` | Show / hide the shortest path                                  |
| `R` | Regenerate a new maze with a new seed (output file is rewritten) |
| `C` | Rotate the wall colour (ANSI colours)                          |
| `Q` | Quit                                                           |

Colours are disabled automatically when stdout is not a terminal, when `TERM=dumb` or when `NO_COLOR` is set. In a terminal, the screen is cleared before the maze is first drawn and before every redraw, so only the current maze is visible; error messages printed before the first view stay visible. The current wall colour and seed are shown under the maze.

## Reusable module

The whole generator is the single class `MazeGenerator` in the standalone module `mazegen.py`, packaged as `mazegen` (see [Packaging](#packaging)).

Basic example:

```python
from mazegen import MazeGenerator

maze = MazeGenerator(
    width=20,
    height=15,
    entry=(0, 0),
    exit=(19, 14),
    output_file="maze.txt",
    perfect=True,
    seed=42,          # optional; None gives a random maze
)
grid = maze.generate()               # list[list[Cell]], indexed grid[y][x]
path = maze.solve()                  # [(0, 0), (0, 1), ..., (19, 14)]
directions = maze.solution_directions()  # "SSE...", N/E/S/W letters
print(maze.render_ascii(show_solution=True))
maze.write_output()                  # optional: write the hex output file
```

- **Custom parameters**: size (`width`, `height`), `entry` / `exit` as `(x, y)` tuples, `perfect` mode and `seed` are passed to the constructor. Invalid parameters raise `TypeError` or `ValueError`. Calling `generate()` again with the same seed returns the same maze; change `maze.seed` before calling it to get a new one.
- **Accessing the structure**: `maze.grid[y][x]` is a `Cell` with `x`, `y` and `walls`, an integer bitmask (`1` = North, `2` = East, `4` = South, `8` = West; a set bit means a closed wall). `maze.get_forty_two_cells()` returns the coordinates of the "42" pattern.
- **Accessing a solution**: `maze.solve()` returns the shortest path as a list of coordinates and `maze.solution_directions()` returns it as a `N`/`E`/`S`/`W` string.


## Packaging

Build the wheel and source distribution with:

```bash
python3 -m build
```

Artifacts are written to `dist/`. Install a generated package in another environment with either file:

```bash
python3 -m pip install dist/mazegen-1.0.0.tar.gz
python3 -m pip install dist/mazegen-1.0.0-py3-none-any.whl
```

The submission also includes both distributable artifacts at the repository root: `mazegen-1.0.0.tar.gz` and `mazegen-1.0.0-py3-none-any.whl`.

## Resources

- [Python documentation: `random`](https://docs.python.org/3/library/random.html)
- [Python documentation: `collections.deque`](https://docs.python.org/3/library/collections.html#collections.deque)
- [Python Packaging User Guide: packaging projects](https://packaging.python.org/en/latest/tutorials/packaging-projects/)
- [Depth-first search](https://en.wikipedia.org/wiki/Depth-first_search)
- [Breadth-first search](https://en.wikipedia.org/wiki/Breadth-first_search)

### AI usage

An AI assistant was used mainly for:

- **Documentation**: organizing and phrasing this `README.md` so that it is clear and well structured, and writing the module, class and function docstrings.
- **Review against the subject**: checking the project against the subject and the evaluation scale, and pointing out the missing points.
- **Small fixes after that review**: case-insensitive configuration keys and `PERFECT` values (`parser.py`), choosing and showing a real seed when `SEED` is missing (`maze_generator.py`), clearing the screen before the first view (`maze_generator.py`, `terminal_ui.py`), and the `PY` variable and `flake8` step in the `Makefile`.

The maze generation algorithm, the overall parser, the terminal display and the design were designed by the team. Every AI suggestion was reviewed, run and checked with `make lint-strict` before being kept.

## Team and project management

### Roles

- **Tekin TEZCAN (`ttezcan`)**: maze generation algorithm: the DFS (recursive backtracker) generator, the "42" pattern protection, the entry/exit checks, the non-perfect (braided) mode and the first version of the output file writer. Also explored a graphical (MLX) display at the beginning of the project.
- **Meltem TAŞKIN (`metaskin`)**: everything around the algorithm: project setup, configuration parser, CLI entry point and error handling, terminal display and interactions (path toggle, regeneration, wall colours), seeded reproducibility, BFS shortest path, integration of the generator into the main flow, typing (flake8 / mypy strict), Makefile, `mazegen` packaging and documentation.
- **Together (pair programming, 20–27 August)**: integrating the algorithm into the main flow, BFS solving, loop and connectivity guarantees, the interactive terminal UI, the `mazegen` package and the final refactors were done side by side on one machine. These commits are pushed from Meltem's account and list Tekin as `Co-authored-by`.

### Planning and how it evolved

- **June**: repository and project structure were created.
- **July**: work was split in parallel: a first graphical display was explored with MLX, while the configuration parser, the terminal display and the CLI entry point were built on a separate branch and merged.
- **Mid-August**: the maze algorithm was implemented (DFS, output file, protected "42" pattern, non-perfect mode).
- **Late August**: working together in pair programming sessions, the algorithm was integrated into the main flow, then the project was hardened: strict typing, validation of every input, BFS solving, guaranteed loops and connectivity in non-perfect mode, the interactive terminal UI, and finally the reusable `mazegen` package and a series of refactors to give it a clean public API.

The initial plan of a graphical display was replaced by a terminal ASCII display, which was simpler to make portable and to test.

### What worked well and what could be improved

- **Worked well**: splitting the early work (algorithm on one side, parser and display on the other) let both parts progress in parallel, and pair programming in late August made the integration fast; small, focused commits and `make lint-strict` (flake8 + strict mypy) made refactoring safe.
- **Could be improved**: the algorithm and the rest of the program were developed separately until late August; agreeing earlier on the shared `MazeGenerator` API and the cell representation, and writing tests from the very beginning, would have made the integration smoother. The display could also be extended with a graphical (MLX) window and a dedicated colour for the "42" pattern.

### Tools

- Git / GitHub for version control and branches
- Python `venv` and `pip`, `make`
- `flake8` and `mypy` (including `--strict`) for code quality
- `build` / `setuptools` for packaging
- An AI assistant for documentation, review and small fixes (see [AI usage](#ai-usage))
