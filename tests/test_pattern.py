"""Tests for placement and rendering of the 42 pattern."""

import io
import unittest
from contextlib import redirect_stderr, redirect_stdout

from mazegen import FORTY_TWO_COORDINATES, MazeGenerator


class FortyTwoPatternTests(unittest.TestCase):
    """Test the shape, walls, visibility, and protected pattern cells."""

    def _create(
        self,
        perfect: bool,
        entry: tuple[int, int] = (0, 0),
        exit_point: tuple[int, int] = (11, 9),
    ) -> MazeGenerator:
        """Create a standard generated maze while capturing console output."""
        with redirect_stdout(io.StringIO()):
            maze = MazeGenerator(
                width=12,
                height=10,
                entry=entry,
                exit=exit_point,
                output_file="/tmp/pattern-test.txt",
                perfect=perfect,
                seed=42,
            )
            maze.generate()
        return maze

    @staticmethod
    def _normalize(pattern: set[tuple[int, int]]) -> set[tuple[int, int]]:
        """Translate a placed pattern back to its zero-based shape."""
        minimum_x = min(x for x, _ in pattern)
        minimum_y = min(y for _, y in pattern)
        return {
            (x - minimum_x, y - minimum_y)
            for x, y in pattern
        }

    def test_pattern_shape_is_preserved_after_placement(self) -> None:
        """Verify that placement only translates the required 42 shape."""
        maze = self._create(perfect=True)
        pattern = maze.get_forty_two_cells()

        self.assertEqual(self._normalize(pattern), FORTY_TWO_COORDINATES)

    def test_pattern_cells_remain_fully_closed_and_visible(self) -> None:
        """Verify pattern masks remain 15 and render as closed cells."""
        maze = self._create(perfect=False)
        pattern = maze.get_forty_two_cells()

        self.assertTrue(pattern)
        self.assertTrue(all(maze.grid[y][x].walls == 15 for x, y in pattern))
        self.assertEqual(maze.render_ascii().count("###"), len(pattern))

    def test_pattern_avoids_required_non_perfect_corridors(self) -> None:
        """Verify corners, centre, entry, and exit stay outside the pattern."""
        maze = self._create(perfect=False, entry=(1, 1), exit_point=(10, 8))
        protected = {
            maze.entry,
            maze.exit,
            (0, 0),
            (maze.width - 1, 0),
            (0, maze.height - 1),
            (maze.width - 1, maze.height - 1),
            (maze.width // 2, maze.height // 2),
        }

        self.assertTrue(maze.get_forty_two_cells().isdisjoint(protected))

    def test_pattern_avoids_entry_and_exit_in_perfect_mode(self) -> None:
        """Verify perfect-mode placement protects both endpoint cells."""
        maze = self._create(perfect=True, entry=(5, 4), exit_point=(6, 5))

        self.assertNotIn(maze.entry, maze.get_forty_two_cells())
        self.assertNotIn(maze.exit, maze.get_forty_two_cells())

    def test_small_maze_omits_pattern_with_console_message(self) -> None:
        """Verify undersized mazes omit the pattern and inform the user."""
        output = io.StringIO()
        with redirect_stderr(output):
            maze = MazeGenerator(
                width=6,
                height=5,
                entry=(0, 0),
                exit=(5, 4),
                output_file="/tmp/small-pattern-test.txt",
                perfect=True,
                seed=42,
            )

        self.assertEqual(maze.get_forty_two_cells(), set())
        self.assertIn(
            "Error: The maze is too small to display the 42 pattern",
            output.getvalue(),
        )


if __name__ == "__main__":
    unittest.main()
