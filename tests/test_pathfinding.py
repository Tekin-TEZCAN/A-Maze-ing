"""Tests for the breadth-first shortest path solver."""

import io
import unittest
from contextlib import redirect_stderr, redirect_stdout

from mazegen import MazeGenerator


class PathfindingTests(unittest.TestCase):
    """Test shortest-path selection, encoding, and unreachable exits."""

    def _closed_maze(self) -> MazeGenerator:
        """Return a small fully closed maze for controlled graph tests."""
        with redirect_stdout(io.StringIO()), redirect_stderr(io.StringIO()):
            return MazeGenerator(
                width=3,
                height=2,
                entry=(0, 0),
                exit=(2, 0),
                output_file="/tmp/pathfinding-test.txt",
                perfect=True,
                seed=42,
            )

    def _open_between(
        self,
        maze: MazeGenerator,
        first: tuple[int, int],
        second: tuple[int, int],
    ) -> None:
        """Open the coherent shared wall between adjacent test cells."""
        first_cell = maze.grid[first[1]][first[0]]
        second_cell = maze.grid[second[1]][second[0]]
        maze._open_passage(first_cell, second_cell)

    def test_bfs_selects_shorter_of_two_routes(self) -> None:
        """Verify that BFS chooses two steps over a four-step detour."""
        maze = self._closed_maze()

        self._open_between(maze, (0, 0), (1, 0))
        self._open_between(maze, (1, 0), (2, 0))
        self._open_between(maze, (0, 0), (0, 1))
        self._open_between(maze, (0, 1), (1, 1))
        self._open_between(maze, (1, 1), (2, 1))
        self._open_between(maze, (2, 1), (2, 0))

        self.assertEqual(maze.solve(), [(0, 0), (1, 0), (2, 0)])
        self.assertEqual(maze.solution_directions(), "EE")

    def test_unreachable_exit_raises_value_error(self) -> None:
        """Verify that solving a closed maze reports an unreachable exit."""
        maze = self._closed_maze()

        with self.assertRaisesRegex(ValueError, "No path exists"):
            maze.solve()


if __name__ == "__main__":
    unittest.main()
