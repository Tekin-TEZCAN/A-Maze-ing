from a_maze_ing_parser import ft_parser
import sys


def ft_grid_creator(file_name) -> None:
    configure_dict = ft_parser(file_name)
    print(configure_dict)
    width = configure_dict["WIDTH"]
    height = configure_dict["HEIGHT"]
    grid = [[15 for _ in range(width)] for _ in range(height)]
    print(grid)
    upwall = "+--"
    downwall = "+--"
    side = "|  "
    for i in range(height):
        for j in range(width):
            print(upwall, end="")
        print("+")
        for k in range(width):
            print(side, end="")
        print("|")
    for l in range(width):
        print(downwall, end="")
    print("+")


if __name__ == "__main__":
    ft_grid_creator(sys.argv[1])
