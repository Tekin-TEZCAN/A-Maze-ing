from typing import Any

Config = dict[str, Any]
Coordinate = tuple[int, int]

FORTY_TWO_COORDINATES: set[Coordinate] = {
    (0, 0), (0, 1), (0, 2),
    (1, 2),
    (2, 2), (2, 3), (2, 4),
    (4, 0), (5, 0), (6, 0),
    (6, 1),
    (6, 2), (5, 2), (4, 2),
    (4, 3),
    (4, 4), (5, 4), (6, 4),
}


def get_forty_two_cells(width: int, height: int) -> set[Coordinate]:
    """Return centred coordinates for a 42 pattern when it fits."""
    pattern_width = 7
    pattern_height = 5

    if width < pattern_width or height < pattern_height:
        print("Warning: The maze is too small to display the 42 pattern.")
        return set()

    start_x = (width - pattern_width) // 2
    start_y = (height - pattern_height) // 2
    return {
        (start_x + x, start_y + y)
        for x, y in FORTY_TWO_COORDINATES
    }


def create_closed_grid(width: int, height: int) -> list[list[int]]:
    """Return a grid whose cells have all four wall bits closed."""
    return [[15 for _ in range(width)] for _ in range(height)]


def render_ascii(
    grid: list[list[int]],
    entry: Coordinate,
    exit_point: Coordinate,
    forty_two_cells: set[Coordinate],
) -> str:
    """Return an ASCII representation of an integer wall grid."""
    if not grid or not grid[0]:
        return ""

    lines: list[str] = []
    for y, row in enumerate(grid):
        north_line: list[str] = []
        cell_line: list[str] = []
        for x, walls in enumerate(row):
            north_wall = "---" if walls & 1 else "   "
            west_wall = "|" if walls & 8 else " "
            north_line.append(f"+{north_wall}")
            cell_line.append(west_wall)

            coordinate = (x, y)
            if coordinate in forty_two_cells:
                content = "###"
            elif coordinate == entry:
                content = " E "
            elif coordinate == exit_point:
                content = " X "
            else:
                content = "   "
            cell_line.append(content)

        north_line.append("+")
        east_wall = "|" if row[-1] & 2 else " "
        cell_line.append(east_wall)
        lines.append("".join(north_line))
        lines.append("".join(cell_line))

    south_line: list[str] = []
    for walls in grid[-1]:
        south_wall = "---" if walls & 4 else "   "
        south_line.append(f"+{south_wall}")
    south_line.append("+")
    lines.append("".join(south_line))
    return "\n".join(lines)


def display_maze(config: Config) -> None:
    """Create and print the legacy closed-grid terminal preview."""
    width = int(config["WIDTH"])
    height = int(config["HEIGHT"])
    entry = tuple(config["ENTRY"])
    exit_point = tuple(config["EXIT"])

    grid = create_closed_grid(width, height)
    forty_two_cells = get_forty_two_cells(width, height)
    maze_text = render_ascii(grid, entry, exit_point, forty_two_cells)
    print(maze_text)
    print("\nE: Entry,\nX: Exit,\n###: Closed 42 cell")
