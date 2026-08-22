import sys

from cell import MazeGenerator
from parser import Config, ft_parser


def generate_maze(config: Config) -> MazeGenerator:
    """Generate, display, save, and return a maze from parsed configuration."""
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
    maze.display_maze(show_solution=True)
    maze.ft_output_file()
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
    except (OSError, ValueError) as error:
        print(f"Error: {error}", file=sys.stderr)
        return 1
    except Exception as error:
        print(f"Unexpected error: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
