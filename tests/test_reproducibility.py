"""Tests for seed-based maze reproducibility."""

import io
import unittest
from contextlib import redirect_stdout

from mazegen import MazeGenerator


class ReproducibilityTests(unittest.TestCase):
    """Test deterministic maze generation with instance-local seeds."""

    def _generate(self, seed: int, perfect: bool) -> MazeGenerator:
        """Create and generate one maze for a seed test."""
        with redirect_stdout(io.StringIO()):
            maze = MazeGenerator(
                width=12,
                height=10,
                entry=(0, 0),
                exit=(11, 9),
                output_file="/tmp/reproducibility-test.txt",
                perfect=perfect,
                seed=seed,
            )
            maze.generate()
        return maze

    @staticmethod
    def _wall_masks(maze: MazeGenerator) -> list[list[int]]:
        """Return a copy of every generated wall bitmask."""
        return [[cell.walls for cell in row] for row in maze.grid]

    def test_same_seed_reproduces_both_modes(self) -> None:
        """Verify equal seeds reproduce grids in both modes."""
        for perfect in (True, False):
            with self.subTest(perfect=perfect):
                first = self._generate(seed=42, perfect=perfect)
                second = self._generate(seed=42, perfect=perfect)

                self.assertEqual(
                    self._wall_masks(first),
                    self._wall_masks(second),
                )
                self.assertEqual(first.solve(), second.solve())

    def test_repeated_generate_resets_random_state(self) -> None:
        """Verify generating twice on one instance is stable."""
        maze = self._generate(seed=42, perfect=False)
        first_masks = self._wall_masks(maze)
        first_path = maze.solve()

        maze.generate()

        self.assertEqual(self._wall_masks(maze), first_masks)
        self.assertEqual(maze.solve(), first_path)

    def test_different_seeds_can_change_the_grid(self) -> None:
        """Verify two different seeds give different walls."""
        first = self._generate(seed=42, perfect=False)
        second = self._generate(seed=43, perfect=False)

        self.assertNotEqual(self._wall_masks(first), self._wall_masks(second))


if __name__ == "__main__":
    unittest.main()
