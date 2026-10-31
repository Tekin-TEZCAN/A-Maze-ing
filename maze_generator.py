"""Connect config parsing, maze generation and terminal display."""

import sys
from random import SystemRandom

from mazegen import MazeGenerator
from parser import Config, parse_config
from terminal_ui import TerminalUI


def generate_maze(config: Config) -> MazeGenerator:
    """Generate, save, display, and return a configured maze."""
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
    """Run the command-line app and return its exit status."""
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
