"""Tests for structural maze rules in both modes."""

import io
import unittest
from collections import deque
from contextlib import redirect_stderr, redirect_stdout

from mazegen import Coordinate, MazeGenerator


class MazeStructureTests(unittest.TestCase):
    """Test graph and wall invariants required in both generation modes."""

    def _generate(
        self,
        perfect: bool,
        width: int = 20,
        height: int = 20,
        seed: int = 42,
    ) -> MazeGenerator:
        """Generate one fixed maze for structural verification."""
        with redirect_stdout(io.StringIO()), redirect_stderr(io.StringIO()):
            maze = MazeGenerator(
                width=width,
                height=height,
                entry=(0, 0),
                exit=(width - 1, height - 1),
                output_file="/tmp/structure-test.txt",
                perfect=perfect,
                seed=seed,
            )
            maze.generate()
        return maze

    @staticmethod
    def _corridors(maze: MazeGenerator) -> set[Coordinate]:
        """Return every coordinate not reserved by the closed pattern."""
        pattern = maze.get_forty_two_cells()
        return {
            (x, y)
            for y in range(maze.height)
            for x in range(maze.width)
            if (x, y) not in pattern
        }

    @staticmethod
    def _open_neighbours(
        maze: MazeGenerator,
        coordinate: Coordinate,
    ) -> list[Coordinate]:
        """Read coherent open neighbours directly from wall bitmasks."""
        x, y = coordinate
        neighbours: list[Coordinate] = []
        directions = (
            (0, -1, 1, 4),
            (1, 0, 2, 8),
            (0, 1, 4, 1),
            (-1, 0, 8, 2),
        )
        for delta_x, delta_y, wall, opposite in directions:
            next_x = x + delta_x
            next_y = y + delta_y
            if not (0 <= next_x < maze.width and 0 <= next_y < maze.height):
                continue
            current = maze.grid[y][x]
            next_cell = maze.grid[next_y][next_x]
            if not current.walls & wall and not next_cell.walls & opposite:
                neighbours.append((next_x, next_y))
        return neighbours

    def _reachable(self, maze: MazeGenerator) -> set[Coordinate]:
        """Return corridor coordinates reachable from the maze entry by BFS."""
        reachable = {maze.entry}
        queue: deque[Coordinate] = deque([maze.entry])
        while queue:
            current = queue.popleft()
            for neighbour in self._open_neighbours(maze, current):
                if neighbour not in reachable:
                    reachable.add(neighbour)
                    queue.append(neighbour)
        return reachable

    def _loop_count(self, maze: MazeGenerator) -> int:
        """Calculate the connected corridor graph's independent loop count."""
        corridors = self._corridors(maze)
        edge_count = sum(
            len(self._open_neighbours(maze, coordinate))
            for coordinate in corridors
        ) // 2
        return edge_count - len(corridors) + 1

    @staticmethod
    def _walls_are_coherent(maze: MazeGenerator) -> bool:
        """Return whether every neighbour pair agrees on its shared wall."""
        horizontal = all(
            bool(maze.grid[y][x].walls & 2)
            == bool(maze.grid[y][x + 1].walls & 8)
            for y in range(maze.height)
            for x in range(maze.width - 1)
        )
        vertical = all(
            bool(maze.grid[y][x].walls & 4)
            == bool(maze.grid[y + 1][x].walls & 1)
            for y in range(maze.height - 1)
            for x in range(maze.width)
        )
        return horizontal and vertical

    @staticmethod
    def _outer_borders_are_closed(maze: MazeGenerator) -> bool:
        """Return whether every cell-facing external wall is closed."""
        north = all(cell.walls & 1 for cell in maze.grid[0])
        south = all(cell.walls & 4 for cell in maze.grid[-1])
        west = all(row[0].walls & 8 for row in maze.grid)
        east = all(row[-1].walls & 2 for row in maze.grid)
        return bool(north and south and west and east)

    @staticmethod
    def _has_open_three_by_three(maze: MazeGenerator) -> bool:
        """Detect a 3x3 region whose twelve internal walls are open."""
        for start_y in range(maze.height - 2):
            for start_x in range(maze.width - 2):
                horizontal_open = all(
                    not maze.grid[y][x].walls & 2
                    for y in range(start_y, start_y + 3)
                    for x in range(start_x, start_x + 2)
                )
                vertical_open = all(
                    not maze.grid[y][x].walls & 4
                    for y in range(start_y, start_y + 2)
                    for x in range(start_x, start_x + 3)
                )
                if horizontal_open and vertical_open:
                    return True
        return False

    def test_shared_walls_and_outer_borders_are_closed(self) -> None:
        """Verify wall coherence and all four closed external borders."""
        for perfect in (True, False):
            with self.subTest(perfect=perfect):
                maze = self._generate(perfect)
                for y in range(maze.height):
                    for x in range(maze.width - 1):
                        east = bool(maze.grid[y][x].walls & 2)
                        west = bool(maze.grid[y][x + 1].walls & 8)
                        self.assertEqual(east, west)
                for y in range(maze.height - 1):
                    for x in range(maze.width):
                        south = bool(maze.grid[y][x].walls & 4)
                        north = bool(maze.grid[y + 1][x].walls & 1)
                        self.assertEqual(south, north)
                self.assertTrue(all(cell.walls & 1 for cell in maze.grid[0]))
                self.assertTrue(all(cell.walls & 4 for cell in maze.grid[-1]))
                self.assertTrue(all(row[0].walls & 8 for row in maze.grid))
                self.assertTrue(all(row[-1].walls & 2 for row in maze.grid))

    def test_perfect_mode_is_a_connected_tree(self) -> None:
        """Verify all corridors are connected without independent loops."""
        maze = self._generate(perfect=True)

        self.assertEqual(self._reachable(maze), self._corridors(maze))
        self.assertEqual(self._loop_count(maze), 0)

    def test_non_perfect_mode_meets_gameplay_structure(self) -> None:
        """Verify connectivity, routes, dead ends, and required corridors."""
        maze = self._generate(perfect=False)
        reachable = self._reachable(maze)
        required = {
            (0, 0),
            (maze.width - 1, 0),
            (0, maze.height - 1),
            (maze.width - 1, maze.height - 1),
            (maze.width // 2, maze.height // 2),
        }
        dead_ends = sum(
            len(self._open_neighbours(maze, coordinate)) == 1
            for coordinate in self._corridors(maze)
        )

        self.assertEqual(reachable, self._corridors(maze))
        self.assertTrue(required.issubset(reachable))
        self.assertGreaterEqual(self._loop_count(maze), 2)
        self.assertLessEqual(dead_ends, 2)
        self.assertFalse(self._has_open_three_by_three(maze))

    def test_properties_across_sizes_seeds_and_modes(self) -> None:
        """Verify structural invariants across a parameter matrix."""
        dimensions = ((3, 3), (6, 5), (8, 6), (12, 10), (21, 15))
        seeds = (0, 7, 42)
        for width, height in dimensions:
            for seed in seeds:
                for perfect in (True, False):
                    with self.subTest(
                        width=width,
                        height=height,
                        seed=seed,
                        perfect=perfect,
                    ):
                        maze = self._generate(
                            perfect=perfect,
                            width=width,
                            height=height,
                            seed=seed,
                        )
                        corridors = self._corridors(maze)
                        reachable = self._reachable(maze)

                        self.assertEqual(reachable, corridors)
                        self.assertTrue(self._walls_are_coherent(maze))
                        self.assertTrue(self._outer_borders_are_closed(maze))
                        self.assertFalse(self._has_open_three_by_three(maze))
                        if perfect:
                            self.assertEqual(self._loop_count(maze), 0)
                        else:
                            required = {
                                (0, 0),
                                (width - 1, 0),
                                (0, height - 1),
                                (width - 1, height - 1),
                                (width // 2, height // 2),
                            }
                            dead_ends = sum(
                                len(self._open_neighbours(maze, point)) == 1
                                for point in corridors
                            )
                            self.assertTrue(required.issubset(reachable))
                            self.assertGreaterEqual(self._loop_count(maze), 2)
                            self.assertLessEqual(dead_ends, 2)


if __name__ == "__main__":
    unittest.main()
