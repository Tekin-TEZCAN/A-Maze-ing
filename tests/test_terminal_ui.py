"""Tests for terminal rendering and user commands."""

import io
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest.mock import patch

from mazegen import MazeGenerator
from terminal_ui import CLEAR_SCREEN, TerminalUI


class TerminalUITests(unittest.TestCase):
    """Test terminal path visibility state and toggle command handling."""

    def _create_ui(
        self,
        colour_enabled: bool = False,
        interactive: bool = False,
        output_file: str = "/tmp/terminal-ui-test.txt",
    ) -> TerminalUI:
        """Return a generated maze wrapped in its terminal UI."""
        with redirect_stdout(io.StringIO()):
            maze = MazeGenerator(
                width=12,
                height=10,
                entry=(0, 0),
                exit=(11, 9),
                output_file=output_file,
                perfect=True,
                seed=42,
            )
            maze.generate()
        return TerminalUI(
            maze,
            colour_enabled=colour_enabled,
            interactive=interactive,
        )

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

    def test_c_command_cycles_wall_colour(self) -> None:
        """Verify the colour command changes only ANSI wall presentation."""
        ui = self._create_ui(colour_enabled=True)
        original_grid = [
            [cell.walls for cell in row]
            for row in ui.maze.grid
        ]

        self.assertIn("\033[37m", ui.render_maze())
        self.assertTrue(ui.handle_command("c"))
        self.assertEqual(ui.wall_colour, "red")
        self.assertIn("\033[31m", ui.render_maze())
        self.assertEqual(
            [[cell.walls for cell in row] for row in ui.maze.grid],
            original_grid,
        )

    def test_no_colour_fallback_returns_plain_ascii(self) -> None:
        """Verify disabled colour produces an ANSI-free maze rendering."""
        ui = self._create_ui(colour_enabled=False)

        self.assertNotIn("\033[", ui.render_maze())
        self.assertEqual(
            ui.render_maze(),
            ui.maze.render_ascii(show_solution=ui.show_solution),
        )

    def test_non_interactive_loop_never_reads_input(self) -> None:
        """Verify a non-TTY session returns without blocking for input."""
        ui = self._create_ui(interactive=False)

        with patch("builtins.input") as mocked_input:
            ui.interaction_loop()

        mocked_input.assert_not_called()

    def test_interactive_loop_applies_commands_until_quit(self) -> None:
        """Verify an interactive command sequence updates each UI state."""
        ui = self._create_ui(interactive=True)
        initial_seed = ui.maze.seed
        output = io.StringIO()

        with patch(
            "builtins.input",
            side_effect=["p", "c", "r", "q"],
        ) as mocked_input:
            with redirect_stdout(output):
                ui.interaction_loop()

        self.assertEqual(mocked_input.call_count, 4)
        self.assertFalse(ui.show_solution)
        self.assertEqual(ui.wall_colour, "red")
        self.assertNotEqual(ui.maze.seed, initial_seed)
        self.assertIn("R: Regenerate with a new seed", output.getvalue())
        self.assertEqual(output.getvalue().count(CLEAR_SCREEN), 3)

    def test_screen_is_cleared_only_before_redraws(self) -> None:
        """Verify the first view and rejected commands keep prior output."""
        ui = self._create_ui(interactive=True)
        output = io.StringIO()

        with patch("builtins.input", side_effect=["x", "p", "q"]):
            with redirect_stdout(output):
                ui.display()
                ui.interaction_loop()

        text = output.getvalue()
        self.assertEqual(text.count(CLEAR_SCREEN), 1)
        self.assertLess(
            text.index("Unknown command"),
            text.index(CLEAR_SCREEN),
        )
        self.assertFalse(text.startswith(CLEAR_SCREEN))

    def test_interactive_loop_handles_closed_input(self) -> None:
        """Verify EOF exits an interactive session without an exception."""
        ui = self._create_ui(interactive=True)

        with patch("builtins.input", side_effect=EOFError):
            with redirect_stdout(io.StringIO()):
                ui.interaction_loop()

    def test_commands_keep_output_and_ui_state_synchronized(self) -> None:
        """Verify only regeneration refreshes the serialized maze file."""
        with tempfile.TemporaryDirectory() as directory:
            output_path = Path(directory) / "maze.txt"
            ui = self._create_ui(output_file=str(output_path))
            ui.maze.write_output()
            original_content = output_path.read_text(encoding="utf-8")

            ui.handle_command("p")
            ui.handle_command("c")
            self.assertEqual(
                output_path.read_text(encoding="utf-8"),
                original_content,
            )

            ui.handle_command("r")
            regenerated_content = output_path.read_text(encoding="utf-8")

        lines = regenerated_content.splitlines()
        expected_grid = [
            "".join(f"{cell.walls:X}" for cell in row)
            for row in ui.maze.grid
        ]
        self.assertNotEqual(regenerated_content, original_content)
        self.assertEqual(lines[:ui.maze.height], expected_grid)
        self.assertEqual(lines[ui.maze.height], "")
        self.assertEqual(lines[-1], ui.maze.solution_directions())
        self.assertTrue(regenerated_content.endswith("\n"))
        self.assertFalse(ui.show_solution)
        self.assertEqual(ui.wall_colour, "red")


if __name__ == "__main__":
    unittest.main()
