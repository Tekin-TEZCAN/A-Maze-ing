*This project has been created as part of the 42 curriculum by metaskin, ttezcan*

# A-Maze-ing

## Description


## Requirements and installation

- Python 3.10 or later
- `venv` and `pip`

Create a virtual environment and install the editable `mazegen` package plus development tools:

```bash
make install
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
make lint-strict  # mypy --strict
make test         # lint, syntax checks, and all unit tests
make clean        # remove caches and build directories (not the root wheel)
```

In an interactive terminal, use `P` to show/hide the shortest path, `R` to regenerate with a new seed, `C` to change wall colour, and `Q` to quit.

## Configuration


## Algorithms and representation


## Reusable module


## Packaging

Build the wheel and source distribution with:

```bash
python3 -m build
```

Artifacts are written to `dist/`. Install a generated wheel in another environment with:

```bash
python3 -m pip install dist/mazegen-1.0.0-py3-none-any.whl
```

The submission also includes the distributable root artifact `mazegen-1.0.0-py3-none-any.whl`.

## Resources

- [Python documentation: `random`](https://docs.python.org/3/library/random.html)
- [Python documentation: `collections.deque`](https://docs.python.org/3/library/collections.html#collections.deque)
- [Python Packaging User Guide: packaging projects](https://packaging.python.org/en/latest/tutorials/packaging-projects/)
- [Depth-first search](https://en.wikipedia.org/wiki/Depth-first_search)
- [Breadth-first search](https://en.wikipedia.org/wiki/Breadth-first_search)

## AI usage

## Team and project management
