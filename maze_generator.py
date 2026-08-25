import sys

from mazegen import MazeGenerator
from parser import Config, ft_parser
from terminal_ui import TerminalUI


def generate_maze(config: Config) -> MazeGenerator:
    """Generate, save, display, and return a configured maze."""
    maze = MazeGenerator(
        width=config["WIDTH"],
        height=config["HEIGHT"],
        entry=config["ENTRY"],
        exit=config["EXIT"],
        output_file=config["OUTPUT_FILE"],
        perfect=config["PERFECT"],
        seed=config.get("SEED"),
    )
    maze.generate()
    maze.ft_output_file()
    terminal = TerminalUI(maze)
    terminal.display()
    terminal.interaction_loop()
    return maze


def main() -> int:
    """Run the command-line application and return its process exit status."""
    if len(sys.argv) != 2:
        print(
            "Usage: python3 a_maze_ing.py <config_file.txt>",
            file=sys.stderr,
        )
        return 1

    try:
        config = ft_parser(sys.argv[1])
        generate_maze(config)
    except (KeyError, OSError, TypeError, ValueError) as error:
        print(f"Error: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
