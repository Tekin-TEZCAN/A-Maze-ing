import sys
from create_window import ft_create_window
from parser import ft_parser

def maze_generator(width, height,mlx):
    pass

def main() -> None:
    ft_create_window()
    
if __name__ == "__main__":
    argv = sys.argv
    if len(argv) != 2:
        print("Usage: python3 a_maze_ing.py <config_file.txt>",file=sys.stderr)
        sys.exit(1)
    config = ft_parser(argv[1])
    ft_create_window(config)
    