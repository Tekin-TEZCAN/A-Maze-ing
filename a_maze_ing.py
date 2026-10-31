"""Entry point of the A-Maze-ing program.

Usage:
    python3 a_maze_ing.py config.txt

The configuration file is the only argument. This file keeps the
program name required by the subject; the work is done by
``maze_generator.main``, whose return value is the exit status.
"""

import sys

from maze_generator import main

if __name__ == "__main__":
    sys.exit(main())
