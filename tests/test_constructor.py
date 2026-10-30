"""Tests for MazeGenerator constructor validation."""

import io
import unittest
from contextlib import redirect_stderr, redirect_stdout
from typing import Any

from mazegen import MazeGenerator


class ConstructorValidationTests(unittest.TestCase):
    """Test validation at the reusable MazeGenerator API boundary."""

    def _create(self, **changes: object) -> MazeGenerator:
        """Construct a generator after applying selected parameter changes."""
        parameters: dict[str, Any] = {
            "width": 8,
            "height": 8,
            "entry": (0, 0),
            "exit": (7, 7),
            "output_file": "/tmp/constructor-test.txt",
            "perfect": True,
            "seed": 42,
        }
        parameters.update(changes)
        with redirect_stdout(io.StringIO()), redirect_stderr(io.StringIO()):
            return MazeGenerator(**parameters)

    def test_valid_parameters_create_grid(self) -> None:
        """Verify that valid public parameters create the requested grid."""
        maze = self._create()

        self.assertEqual(len(maze.grid), 8)
        self.assertEqual(len(maze.grid[0]), 8)

    def test_non_positive_dimensions_are_rejected(self) -> None:
        """Verify that empty or negative dimensions cannot create a maze."""
        for changes in ({"width": 0}, {"height": -1}):
            with self.subTest(changes=changes):
                with self.assertRaisesRegex(ValueError, "must be positive"):
                    self._create(**changes)

    def test_boolean_dimension_is_rejected(self) -> None:
        """Verify that bool is not accepted through its int subclassing."""
        with self.assertRaisesRegex(TypeError, "must be integers"):
            self._create(width=True)

    def test_invalid_coordinates_are_rejected(self) -> None:
        """Verify coordinate shape, bounds, and distinctness constraints."""
        invalid_cases = (
            ({"entry": [0, 0]}, TypeError, "tuple of two integers"),
            ({"exit": (8, 7)}, ValueError, "outside the maze"),
            ({"exit": (0, 0)}, ValueError, "must be different"),
        )
        for changes, error_type, message in invalid_cases:
            with self.subTest(changes=changes):
                with self.assertRaisesRegex(error_type, message):
                    self._create(**changes)

    def test_invalid_option_types_are_rejected(self) -> None:
        """Verify strict types for output path, mode, and optional seed."""
        invalid_cases = (
            ({"output_file": 42}, "output_file must be a string"),
            ({"perfect": 1}, "perfect must be a boolean"),
            ({"seed": "42"}, "seed must be an integer or None"),
        )
        for changes, message in invalid_cases:
            with self.subTest(changes=changes):
                with self.assertRaisesRegex(TypeError, message):
                    self._create(**changes)

    def test_non_perfect_dimensions_must_support_two_loops(self) -> None:
        """Verify that non-perfect dimensions can contain two loops."""
        with self.assertRaisesRegex(ValueError, "cannot provide two loops"):
            self._create(
                width=2,
                height=2,
                entry=(0, 0),
                exit=(1, 1),
                perfect=False,
            )


if __name__ == "__main__":
    unittest.main()
