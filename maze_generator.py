import sys

from cell import Maze
from parser import Config, ft_parser


def generate_maze(config: Config) -> Maze:
    """Create, generate, display, and save a maze from parsed configuration."""
    maze = Maze(
        width=config["WIDTH"],
        height=config["HEIGHT"],
        entry=config["ENTRY"],
        exit=config["EXIT"],
        output_file=config["OUTPUT_FILE"],
        perfect=config["PERFECT"],
        seed=config.get("SEED"),
    )
    maze.display_maze(maze.perfect)
    maze.ft_output_file()
    return maze


def main() -> None:
    if len(sys.argv) != 2:
        print(
            "Usage: python3 a_maze_ing.py <config_file.txt>",
            file=sys.stderr,
        )
        sys.exit(1)

    config = ft_parser(sys.argv[1])
    generate_maze(config)


if __name__ == "__main__":
    main()
