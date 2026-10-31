"""Connect config parsing, maze generation and terminal display.

Program flow of ``python3 a_maze_ing.py config.txt``:
    1. ``main`` checks that exactly one argument is given.
    2. ``parse_config`` reads and validates the configuration.
    3. ``generate_maze`` clears the screen (terminal only), picks
       a random seed when SEED is missing, generates the maze,
       writes OUTPUT_FILE and shows the maze with its commands.

The seed in use is always shown under the maze, so any maze can
be replayed by copying it into ``SEED=`` in the configuration.

Exit status: 0 on success, 1 on any error, 130 on Ctrl+C. Errors
are printed as one ``Error: ...`` line on stderr, never as a
traceback.
"""

import sys
from random import SystemRandom

from mazegen import MazeGenerator
from parser import Config, parse_config
from terminal_ui import TerminalUI


def generate_maze(config: Config) -> MazeGenerator:
    """Generate, save, display, and return a configured maze.

    Args:
        config: Validated configuration from ``parse_config``.

    Returns:
        The generated maze.

    Raises:
        OSError: If the output file cannot be written.
        ValueError: If the maze cannot be generated.
    """
    if TerminalUI.terminal_is_interactive():
        TerminalUI.clear_screen()
    seed = config.get("SEED")
    if seed is None:
        seed = SystemRandom().getrandbits(64)
    maze = MazeGenerator(
        width=config["WIDTH"],
        height=config["HEIGHT"],
        entry=config["ENTRY"],
        exit=config["EXIT"],
        output_file=config["OUTPUT_FILE"],
        perfect=config["PERFECT"],
        seed=seed,
    )
    maze.generate()
    maze.write_output()
    terminal = TerminalUI(maze)
    terminal.display()
    terminal.interaction_loop()
    return maze


def main() -> int:
    """Run the command-line app and return its exit status.

    Returns:
        0 on success, 1 on error, 130 on Ctrl+C.
    """
    if len(sys.argv) != 2:
        print(
            "Usage: python3 a_maze_ing.py <config_file.txt>",
            file=sys.stderr,
        )
        return 1

    try:
        config = parse_config(sys.argv[1])
        generate_maze(config)
    except (KeyError, OSError, TypeError, ValueError) as error:
        print(f"Error: {error}", file=sys.stderr)
        return 1
    except KeyboardInterrupt:
        print("\nError: interrupted by user", file=sys.stderr)
        return 130
    return 0


if __name__ == "__main__":
    sys.exit(main())
