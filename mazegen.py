"""Generate, solve and write reusable mazes.

This standalone module holds the ``MazeGenerator`` class. It only
uses the Python standard library, so it can be imported by any
later project. The full guide is in README.md.

Algorithm:
    1. Every cell starts with its four walls closed.
    2. The "42" pattern cells are reserved near the centre and
       stay fully closed. With ``perfect=False`` the pattern never
       covers the four corners, the centre, the entry or the exit.
    3. An iterative depth-first search (recursive backtracker)
       carves a spanning tree: a perfect maze with one path
       between any two cells and no 3x3 open area.
    4. With ``perfect=False`` the maze is braided: each dead end
       opens one closed wall, then walls are opened until at
       least two independent loops exist. An extra wall that
       would create a 3x3 open area is closed again.

All randomness comes from ``random.Random(seed)``, so the same
parameters and seed always give the same maze.

Wall encoding (one bit per closed wall, one hex digit per cell):
    North = 1, East = 2, South = 4, West = 8.
    For example ``F`` is a closed cell, ``A`` has East and West.

Example::

    from mazegen import MazeGenerator

    maze = MazeGenerator(
        width=20, height=15, entry=(0, 0), exit=(19, 14),
        output_file="maze.txt", perfect=True, seed=42,
    )
    grid = maze.generate()       # grid[y][x] is a Cell
    walls = grid[0][0].walls     # bitmask of closed walls
    path = maze.solve()          # [(0, 0), ..., (19, 14)]
    letters = maze.solution_directions()   # for example "EESW"
    maze.write_output()          # writes maze.txt
    print(maze.render_ascii(show_solution=True))
"""

import sys
from collections import deque
from itertools import pairwise
from random import Random
from typing import Final

__all__ = ["Cell", "MazeGenerator"]

Coordinate = tuple[int, int]

NORTH: Final[int] = 1
EAST: Final[int] = 2
SOUTH: Final[int] = 4
WEST: Final[int] = 8
ALL_WALLS: Final[int] = NORTH | EAST | SOUTH | WEST
DIRECTION_WALL_PAIRS: Final[dict[Coordinate, tuple[int, int]]] = {
    (1, 0): (EAST, WEST),
    (-1, 0): (WEST, EAST),
    (0, 1): (SOUTH, NORTH),
    (0, -1): (NORTH, SOUTH),
}
DIRECTION_LETTERS: Final[dict[Coordinate, str]] = {
    (0, -1): "N",
    (1, 0): "E",
    (0, 1): "S",
    (-1, 0): "W",
}
DEAD_END_WALL_MASKS: Final[frozenset[int]] = frozenset({
    NORTH | EAST | SOUTH,
    NORTH | EAST | WEST,
    NORTH | SOUTH | WEST,
    EAST | SOUTH | WEST,
})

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


class Cell:
    """Represent one maze cell and its four-wall integer bitmask.

    Attributes:
        x: Column index of the cell.
        y: Row index of the cell.
        walls: Bitmask of closed walls (N=1, E=2, S=4, W=8).
        is_visited: Whether generation has already reached it.
    """

    def __init__(self, x: int, y: int, walls: int) -> None:
        """Initialize a cell coordinate, wall mask, and visit state.

        Args:
            x: Column index of the cell.
            y: Row index of the cell.
            walls: Bitmask of closed walls (N=1, E=2, S=4, W=8).
        """
        self.x = x
        self.y = y
        self.walls = walls
        self.is_visited = False


class MazeGenerator:
    """Generate, solve, render, and serialize reproducible mazes.

    Attributes:
        width: Number of columns.
        height: Number of rows.
        entry: Entry cell as ``(x, y)``.
        exit: Exit cell as ``(x, y)``.
        output_file: Path written by ``write_output``.
        perfect: True for one path, False for a maze with loops.
        seed: Seed used by ``generate``; change it for a new maze.
        rng: Random source rebuilt from ``seed`` by ``generate``.
        forty_two_cells: Cells of the "42" pattern.
        grid: Cells indexed as ``grid[y][x]``.
    """

    def __init__(
        self,
        width: int,
        height: int,
        entry: Coordinate,
        exit: Coordinate,
        output_file: str,
        perfect: bool,
        seed: int | None = None,
    ) -> None:
        """Store parameters and build the pattern and closed grid.

        Args:
            width: Number of columns, at least 1.
            height: Number of rows, at least 1.
            entry: Entry cell as an ``(x, y)`` tuple.
            exit: Exit cell as an ``(x, y)`` tuple, not ``entry``.
            output_file: Path written by ``write_output``.
            perfect: True for a single-path maze, False for loops.
            seed: Random seed; ``None`` gives a random maze.

        Raises:
            TypeError: If a parameter has the wrong type.
            ValueError: If a parameter has an invalid value.
        """
        self._validate_parameters(
            width,
            height,
            entry,
            exit,
            output_file,
            perfect,
            seed,
        )
        self.width = width
        self.height = height
        self.entry = entry
        self.exit = exit
        self.output_file = output_file
        self.perfect = perfect
        self.seed = seed
        self.rng = Random(seed)
        self.forty_two_cells = self._find_forty_two_cells()
        self.grid = self._create_closed_grid()

    @staticmethod
    def _validate_coordinate(name: str, coordinate: object) -> Coordinate:
        """Validate and return one public API coordinate.

        Args:
            name: Parameter name used in the error message.
            coordinate: Value to check.

        Returns:
            The coordinate as an ``(x, y)`` tuple.

        Raises:
            TypeError: If it is not a tuple of two integers.
        """
        if (
            not isinstance(coordinate, tuple)
            or len(coordinate) != 2
            or any(type(value) is not int for value in coordinate)
        ):
            raise TypeError(f"{name} must be a tuple of two integers")
        return coordinate

    @classmethod
    def _validate_parameters(
        cls,
        width: object,
        height: object,
        entry: object,
        exit_point: object,
        output_file: object,
        perfect: object,
        seed: object,
    ) -> None:
        """Validate every parameter accepted by the constructor.

        Args:
            width: Number of columns.
            height: Number of rows.
            entry: Entry cell.
            exit_point: Exit cell.
            output_file: Output file path.
            perfect: Perfect-maze flag.
            seed: Random seed or ``None``.

        Raises:
            TypeError: If a parameter has the wrong type.
            ValueError: If a parameter has an invalid value.
        """
        if type(width) is not int or type(height) is not int:
            raise TypeError("width and height must be integers")
        if width <= 0 or height <= 0:
            raise ValueError("width and height must be positive")
        if type(perfect) is not bool:
            raise TypeError("perfect must be a boolean")
        if seed is not None and type(seed) is not int:
            raise TypeError("seed must be an integer or None")
        if not isinstance(output_file, str):
            raise TypeError("output_file must be a string")
        if not output_file:
            raise ValueError("output_file cannot be empty")

        valid_entry = cls._validate_coordinate("entry", entry)
        valid_exit = cls._validate_coordinate("exit", exit_point)
        entry_x, entry_y = valid_entry
        exit_x, exit_y = valid_exit
        if not (0 <= entry_x < width and 0 <= entry_y < height):
            raise ValueError("entry is outside the maze")
        if not (0 <= exit_x < width and 0 <= exit_y < height):
            raise ValueError("exit is outside the maze")
        if valid_entry == valid_exit:
            raise ValueError("entry and exit must be different")
        maximum_loops = (width - 1) * (height - 1)
        if not perfect and maximum_loops < 2:
            raise ValueError(
                "maze dimensions cannot provide two loops when perfect=False"
            )

    def get_forty_two_cells(self) -> set[Coordinate]:
        """Return a copy of the fully closed 42 pattern cells.

        Returns:
            The ``(x, y)`` coordinates of the 42 pattern cells.
        """
        return set(self.forty_two_cells)

    def _find_forty_two_cells(self) -> set[Coordinate]:
        """Find a central 42 placement that keeps corridors open.

        Returns:
            The pattern cells, or an empty set when it does not fit.
        """
        pattern_width = 7
        pattern_height = 5

        if self.width < pattern_width or self.height < pattern_height:
            print(
                "Error: The maze is too small to display the 42 pattern.",
                file=sys.stderr,
            )
            return set()

        protected = {self.entry, self.exit}
        if not self.perfect:
            protected.update({
                (0, 0),
                (self.width - 1, 0),
                (0, self.height - 1),
                (self.width - 1, self.height - 1),
                (self.width // 2, self.height // 2),
            })

        centre_x = (self.width - pattern_width) // 2
        centre_y = (self.height - pattern_height) // 2
        starts = [
            (start_x, start_y)
            for start_y in range(self.height - pattern_height + 1)
            for start_x in range(self.width - pattern_width + 1)
        ]
        starts.sort(key=lambda point: (
            abs(point[0] - centre_x) + abs(point[1] - centre_y),
            point[1],
            point[0],
        ))

        for start_x, start_y in starts:
            pattern = {
                (start_x + x, start_y + y)
                for x, y in FORTY_TWO_COORDINATES
            }
            if (
                pattern.isdisjoint(protected)
                and self._pattern_preserves_connectivity(pattern)
            ):
                return pattern

        print(
            "Error: The maze is too small to display the 42 pattern "
            "without blocking a required corridor.",
            file=sys.stderr,
        )
        return set()

    def _pattern_preserves_connectivity(
        self,
        pattern: set[Coordinate],
    ) -> bool:
        """Return whether non-pattern coordinates form one component.

        Args:
            pattern: Cells reserved for the 42 pattern.

        Returns:
            True if every other cell is reachable from the others.
        """
        corridors = {
            (x, y)
            for y in range(self.height)
            for x in range(self.width)
            if (x, y) not in pattern
        }
        if not corridors:
            return False

        reachable = {next(iter(corridors))}
        queue: deque[Coordinate] = deque(reachable)
        while queue:
            x, y = queue.popleft()
            for neighbour in (
                (x - 1, y),
                (x + 1, y),
                (x, y - 1),
                (x, y + 1),
            ):
                if neighbour in corridors and neighbour not in reachable:
                    reachable.add(neighbour)
                    queue.append(neighbour)
        return reachable == corridors

    def _separate_forty_two_cells(self) -> None:
        """Mark reserved 42 cells as visited before maze generation."""
        forty_two_cells = list(self.get_forty_two_cells())
        for i in forty_two_cells:
            self.grid[i[1]][i[0]].is_visited = True

    def _create_closed_grid(self) -> list[list[Cell]]:
        """Return a cell grid initialized with all four walls closed.

        Returns:
            A ``height`` x ``width`` grid of closed cells.
        """
        return [
            [Cell(i, j, ALL_WALLS) for i in range(self.width)]
            for j in range(self.height)
        ]

    def render_ascii(self, show_solution: bool = False) -> str:
        """Render the maze with an optional shortest-path overlay.

        Args:
            show_solution: Draw the shortest path when True.

        Returns:
            The maze as a multi-line ASCII string.
        """
        if not self.grid or not self.grid[0]:
            return ""

        forty_two_cells = self.get_forty_two_cells()
        solution_cells = set(self.solve()) if show_solution else set()

        lines: list[str] = []

        for y, row in enumerate(self.grid):
            north_line: list[str] = []
            cell_line: list[str] = []

            for x, walls in enumerate(row):
                north_wall = "---" if walls.walls & NORTH else "   "
                west_wall = "|" if walls.walls & WEST else " "

                north_line.append(f"+{north_wall}")
                cell_line.append(west_wall)

                coordinate = (x, y)
                if coordinate in forty_two_cells:
                    content = "###"
                elif coordinate == self.entry:
                    content = " E "
                elif coordinate == self.exit:
                    content = " X "
                elif coordinate in solution_cells:
                    content = "..."
                else:
                    content = "   "

                cell_line.append(content)

            north_line.append("+")
            east_wall = "|" if row[-1].walls & EAST else " "
            cell_line.append(east_wall)

            lines.append("".join(north_line))
            lines.append("".join(cell_line))

        south_line: list[str] = []
        for walls in self.grid[-1]:
            south_wall = "---" if walls.walls & SOUTH else "   "
            south_line.append(f"+{south_wall}")
        south_line.append("+")
        lines.append("".join(south_line))

        return "\n".join(lines)

    def _neighbour_coordinates(self, cell: Cell) -> list[Coordinate]:
        """Return in-bounds cardinal neighbours of a cell.

        Args:
            cell: Cell whose neighbours are wanted.

        Returns:
            The coordinates of the neighbours inside the maze.
        """
        neighbours: list[Coordinate] = []
        if 0 < cell.x:
            neighbours.append((cell.x - 1, cell.y))
        if cell.x < self.width - 1:
            neighbours.append((cell.x + 1, cell.y))
        if 0 < cell.y:
            neighbours.append((cell.x, cell.y - 1))
        if cell.y < self.height - 1:
            neighbours.append((cell.x, cell.y + 1))
        return neighbours

    def _unvisited_coordinates(
        self, lst: list[Coordinate]
    ) -> list[Coordinate]:
        """Keep only the coordinates not visited by generation.

        Args:
            lst: Coordinates to filter.

        Returns:
            The coordinates whose cells are not visited yet.
        """
        not_visited: list[Coordinate] = []
        for i in lst:
            if not self.grid[i[1]][i[0]].is_visited:
                not_visited.append(i)
        return not_visited

    def _open_passage(
        self, current_cell: Cell, next_cell: Cell
    ) -> None:
        """Open the coherent shared wall between two adjacent cells.

        Args:
            current_cell: First cell.
            next_cell: Adjacent cell sharing the wall.
        """
        diff_y = next_cell.y - current_cell.y
        diff_x = next_cell.x - current_cell.x
        wall_break = DIRECTION_WALL_PAIRS[(diff_x, diff_y)]
        current_cell.walls = current_cell.walls & ~wall_break[0]
        next_cell.walls = next_cell.walls & ~wall_break[1]

    def _open_neighbours(self, coordinate: Coordinate) -> list[Coordinate]:
        """Return neighbours reachable through open passages.

        Args:
            coordinate: Cell to start from.

        Returns:
            The coordinates of the neighbours with no wall between.
        """
        x, y = coordinate
        current = self.grid[y][x]
        neighbours: list[Coordinate] = []

        for next_x, next_y in self._neighbour_coordinates(current):
            diff = (next_x - x, next_y - y)
            current_wall, next_wall = DIRECTION_WALL_PAIRS[diff]
            next_cell = self.grid[next_y][next_x]
            if not current.walls & current_wall \
                    and not next_cell.walls & next_wall:
                neighbours.append((next_x, next_y))
        return neighbours

    def solve(self) -> list[Coordinate]:
        """Return a shortest entry-to-exit path found with BFS.

        Returns:
            The path cells from entry to exit, both included.

        Raises:
            ValueError: If the exit cannot be reached.
        """
        parents: dict[Coordinate, Coordinate | None] = {self.entry: None}
        queue: deque[Coordinate] = deque([self.entry])

        while queue:
            current = queue.popleft()
            if current == self.exit:
                break
            for neighbour in self._open_neighbours(current):
                if neighbour not in parents:
                    parents[neighbour] = current
                    queue.append(neighbour)

        if self.exit not in parents:
            raise ValueError("No path exists between ENTRY and EXIT")

        path: list[Coordinate] = []
        current_path_cell: Coordinate | None = self.exit
        while current_path_cell is not None:
            path.append(current_path_cell)
            current_path_cell = parents[current_path_cell]
        path.reverse()
        return path

    def solution_directions(self) -> str:
        """Encode the shortest solution using N, E, S, and W letters.

        Returns:
            The shortest path as a string such as ``"EESSW"``.

        Raises:
            ValueError: If the exit cannot be reached.
        """
        path = self.solve()
        directions: list[str] = []

        for current, next_cell in pairwise(path):
            difference = (
                next_cell[0] - current[0],
                next_cell[1] - current[1],
            )
            directions.append(DIRECTION_LETTERS[difference])
        return "".join(directions)

    def _carve_with_dfs(self) -> None:
        """Carve a perfect maze with an iterative backtracker DFS."""
        start_x = self.rng.randint(0, self.width - 1)
        start_y = self.rng.randint(0, self.height - 1)
        self._separate_forty_two_cells()

        while self.grid[start_y][start_x].is_visited:
            start_x = self.rng.randint(0, self.width - 1)
            start_y = self.rng.randint(0, self.height - 1)

        stack: list[Cell] = []
        start_cell = self.grid[start_y][start_x]
        start_cell.is_visited = True
        stack.append(start_cell)
        while stack:
            current_point = stack[-1]
            neighbours = self._neighbour_coordinates(current_point)
            neighbours = self._unvisited_coordinates(neighbours)
            if neighbours:
                next_x, next_y = self.rng.choice(neighbours)
                next_point = self.grid[next_y][next_x]
                stack.append(next_point)
                next_point.is_visited = True
                self._open_passage(current_point, next_point)
            else:
                stack.pop()

    def _closed_braid_candidates(
        self,
        current_cell: Cell,
        around_vertex: list[Coordinate],
    ) -> list[Coordinate]:
        """Return safe closed-wall neighbours available for braiding.

        Args:
            current_cell: Dead-end cell to open.
            around_vertex: Neighbour coordinates of that cell.

        Returns:
            The neighbours outside the 42 pattern behind a closed wall.
        """
        closed_walls: list[Coordinate] = []
        forty_two = self.get_forty_two_cells()
        for x, y in around_vertex:
            if (x, y) not in forty_two:
                diff_x = x - current_cell.x
                diff_y = y - current_cell.y
                wall_break = DIRECTION_WALL_PAIRS[(diff_x, diff_y)]
                if current_cell.walls & wall_break[0]:
                    closed_walls.append((x, y))
        return closed_walls

    def _carve_braided_maze(self) -> None:
        """Add safe loops to a DFS maze and reduce its dead ends.

        Raises:
            ValueError: If two loops cannot be created safely.
        """
        self._carve_with_dfs()
        closed_walls: list[Coordinate] = []
        for i in range(self.height):
            for j in range(self.width):
                current_cell = self.grid[i][j]
                if current_cell.walls in DEAD_END_WALL_MASKS:
                    around_vertex = self._neighbour_coordinates(current_cell)
                    closed_walls = self._closed_braid_candidates(
                        current_cell,
                        around_vertex,
                    )
                    if closed_walls:
                        x, y = self.rng.choice(closed_walls)
                        next_cell = self.grid[y][x]
                        self._open_passage(current_cell, next_cell)
        self._ensure_minimum_loops(2)

    def _count_independent_loops(self) -> int:
        """Return the cycle rank of the connected non-pattern graph.

        Returns:
            The number of independent loops in the maze.
        """
        pattern = self.get_forty_two_cells()
        coordinates = [
            (x, y)
            for y in range(self.height)
            for x in range(self.width)
            if (x, y) not in pattern
        ]
        edges = sum(
            len(self._open_neighbours(coordinate))
            for coordinate in coordinates
        ) // 2
        return edges - len(coordinates) + 1

    def _has_open_three_by_three(self) -> bool:
        """Return whether any 3x3 block has every internal wall open.

        Returns:
            True if the maze contains a 3x3 open area.
        """
        for start_y in range(self.height - 2):
            for start_x in range(self.width - 2):
                horizontal_open = all(
                    not self.grid[y][x].walls & EAST
                    for y in range(start_y, start_y + 3)
                    for x in range(start_x, start_x + 2)
                )
                vertical_open = all(
                    not self.grid[y][x].walls & SOUTH
                    for y in range(start_y, start_y + 2)
                    for x in range(start_x, start_x + 3)
                )
                if horizontal_open and vertical_open:
                    return True
        return False

    def _ensure_minimum_loops(self, minimum: int) -> None:
        """Open safe interior walls until enough loops exist.

        Args:
            minimum: Number of independent loops required.

        Raises:
            ValueError: If the loops would need a 3x3 open area.
        """
        if self._count_independent_loops() >= minimum:
            return

        pattern = self.get_forty_two_cells()
        candidates: list[tuple[Cell, Cell]] = []
        for y in range(self.height):
            for x in range(self.width):
                if (x, y) in pattern:
                    continue
                current = self.grid[y][x]
                if x + 1 < self.width and (x + 1, y) not in pattern \
                        and current.walls & EAST:
                    candidates.append((current, self.grid[y][x + 1]))
                if y + 1 < self.height and (x, y + 1) not in pattern \
                        and current.walls & SOUTH:
                    candidates.append((current, self.grid[y + 1][x]))
        self.rng.shuffle(candidates)

        for current, next_cell in candidates:
            original_current = current.walls
            original_next = next_cell.walls
            self._open_passage(current, next_cell)
            if self._has_open_three_by_three():
                current.walls = original_current
                next_cell.walls = original_next
                continue
            if self._count_independent_loops() >= minimum:
                return

        raise ValueError(
            f"Cannot create {minimum} loops without a 3x3 open area"
        )

    def write_output(self) -> None:
        """Write the hex grid and shortest-path footer to disk.

        Raises:
            OSError: If the output file cannot be written.
            ValueError: If the exit cannot be reached.
        """
        grid_lines = [
            "".join(f"{cell.walls:X}" for cell in row)
            for row in self.grid
        ]
        footer = [
            "",
            f"{self.entry[0]},{self.entry[1]}",
            f"{self.exit[0]},{self.exit[1]}",
            self.solution_directions(),
        ]
        content = "\n".join(grid_lines + footer) + "\n"

        with open(self.output_file, "w", encoding="utf-8") as file:
            file.write(content)

    def generate(self) -> list[list[Cell]]:
        """Reset and generate the maze, then return its cell grid.

        Returns:
            The generated grid, indexed as ``grid[y][x]``.

        Raises:
            ValueError: If the playable mode cannot get two loops.
        """
        self.rng = Random(self.seed)
        self.grid = self._create_closed_grid()
        if self.perfect:
            self._carve_with_dfs()
        else:
            self._carve_braided_maze()
        return self.grid
