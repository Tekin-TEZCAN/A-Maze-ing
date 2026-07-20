import sys
from typing import Any

from parser import ft_parser
from terminal_display import display_maze


def maze_generator(width: int, height: int, display: Any) -> None:
    del width, height, display


def main() -> None:
    if len(sys.argv) != 2:
        print(
            "Usage: python3 a_maze_ing.py <config_file.txt>",
            file=sys.stderr,
        )
        sys.exit(1)

    config = ft_parser(sys.argv[1])
    display_maze(config)


if __name__ == "__main__":
    main()
