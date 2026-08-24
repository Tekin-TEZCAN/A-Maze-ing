import io
import unittest
from contextlib import redirect_stdout

from cell import MazeGenerator
from terminal_ui import TerminalUI


class TerminalUITests(unittest.TestCase):
    """Test terminal path visibility state and toggle command handling."""

    def _create_ui(self) -> TerminalUI:
        """Return a generated maze wrapped in its terminal UI."""
        with redirect_stdout(io.StringIO()):
            maze = MazeGenerator(
                width=12,
                height=10,
                entry=(0, 0),
                exit=(11, 9),
                output_file="/tmp/terminal-ui-test.txt",
                perfect=True,
                seed=42,
            )
            maze.generate()
        return TerminalUI(maze)

    def test_path_is_visible_initially(self) -> None:
        """Verify the initial UI preserves the existing visible-path view."""
        ui = self._create_ui()

        self.assertTrue(ui.show_solution)
        self.assertIn("...", ui.render_maze())

    def test_p_command_toggles_path_without_changing_grid(
        self,
    ) -> None:
        """Verify toggling changes path state but not wall data."""
        ui = self._create_ui()
        original_grid = [
            [cell.walls for cell in row]
            for row in ui.maze.grid
        ]

        self.assertTrue(ui.handle_command("p"))
        self.assertFalse(ui.show_solution)
        self.assertNotIn("...", ui.render_maze())
        self.assertEqual(
            [[cell.walls for cell in row] for row in ui.maze.grid],
            original_grid,
        )

        self.assertTrue(ui.handle_command("P"))
        self.assertTrue(ui.show_solution)
        self.assertIn("...", ui.render_maze())

    def test_unknown_command_does_not_change_state(self) -> None:
        """Verify unsupported input is rejected without a state change."""
        ui = self._create_ui()

        self.assertFalse(ui.handle_command("unknown"))
        self.assertTrue(ui.show_solution)

    def test_r_command_regenerates_with_new_seed(self) -> None:
        """Verify regeneration changes seed and grid but preserves UI state."""
        ui = self._create_ui()
        ui.toggle_path()
        original_seed = ui.maze.seed
        original_grid = [
            [cell.walls for cell in row]
            for row in ui.maze.grid
        ]

        self.assertTrue(ui.handle_command("r"))

        regenerated_grid = [
            [cell.walls for cell in row]
            for row in ui.maze.grid
        ]
        self.assertNotEqual(ui.maze.seed, original_seed)
        self.assertNotEqual(regenerated_grid, original_grid)
        self.assertFalse(ui.show_solution)
        self.assertEqual(ui.maze.entry, (0, 0))
        self.assertEqual(ui.maze.exit, (11, 9))
        self.assertIn(f"Seed: {ui.maze.seed}", ui.render())

    def test_regenerate_seed_sequence_is_reproducible(self) -> None:
        """Verify equal initial seeds produce equal regenerate sequences."""
        first = self._create_ui()
        second = self._create_ui()

        first.handle_command("r")
        second.handle_command("R")

        self.assertEqual(first.maze.seed, second.maze.seed)
        self.assertEqual(
            [[cell.walls for cell in row] for row in first.maze.grid],
            [[cell.walls for cell in row] for row in second.maze.grid],
        )


if __name__ == "__main__":
    unittest.main()
