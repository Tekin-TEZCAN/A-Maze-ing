"""Tests for the command-line entry point and its exit codes."""

import io
import subprocess
import sys
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from unittest.mock import patch

from maze_generator import generate_maze, main
from parser import parse_config
from terminal_ui import CLEAR_SCREEN

PROJECT_ROOT = Path(__file__).resolve().parents[1]
ENTRY_POINT = PROJECT_ROOT / "a_maze_ing.py"


class CLITests(unittest.TestCase):
    """Test command-line exit codes and user-facing errors."""

    def _run(self, *arguments: str) -> subprocess.CompletedProcess[str]:
        """Run the CLI in a captured non-interactive subprocess."""
        return subprocess.run(
            [sys.executable, str(ENTRY_POINT), *arguments],
            cwd=PROJECT_ROOT,
            capture_output=True,
            text=True,
            timeout=10,
            check=False,
        )

    @staticmethod
    def _write_config(
        directory: Path,
        output_file: Path,
        extra_content: str = "",
        width: int = 10,
        height: int = 8,
    ) -> Path:
        """Write and return a minimal valid CLI configuration file."""
        config_path = directory / "config.txt"
        content = (
            f"WIDTH={width}\n"
            f"HEIGHT={height}\n"
            "ENTRY=0,0\n"
            f"EXIT={width - 1},{height - 1}\n"
            f"OUTPUT_FILE={output_file}\n"
            "PERFECT=True\n"
            "SEED=42\n"
            f"{extra_content}"
        )
        config_path.write_text(content, encoding="utf-8")
        return config_path

    def assert_clean_error(
        self,
        result: subprocess.CompletedProcess[str],
    ) -> None:
        """Assert a failed CLI run reports an error, no traceback."""
        self.assertNotEqual(result.returncode, 0)
        self.assertTrue(result.stderr.strip())
        self.assertNotIn("Traceback", result.stderr)

    def test_missing_argument_returns_usage_error(self) -> None:
        """Verify a missing argument exits non-zero with usage."""
        result = self._run()

        self.assert_clean_error(result)
        self.assertIn("Usage:", result.stderr)

    def test_missing_config_file_returns_clean_error(self) -> None:
        """Verify a missing config file exits without traceback."""
        result = self._run("/tmp/a-maze-ing-missing-config.txt")

        self.assert_clean_error(result)
        self.assertIn("not found", result.stderr)

    def test_bad_config_syntax_returns_clean_error(self) -> None:
        """Verify bad config syntax fails with a clean error."""
        with tempfile.TemporaryDirectory() as directory_name:
            directory = Path(directory_name)
            config_path = directory / "bad-config.txt"
            config_path.write_text("WIDTH\n", encoding="utf-8")

            result = self._run(str(config_path))

        self.assert_clean_error(result)
        self.assertIn("Error reading configuration", result.stderr)

    def test_output_write_error_returns_clean_error(self) -> None:
        """Verify an invalid output path is reported cleanly."""
        with tempfile.TemporaryDirectory() as directory_name:
            directory = Path(directory_name)
            config_path = self._write_config(directory, directory)

            result = self._run(str(config_path))

        self.assert_clean_error(result)
        self.assertIn("Error:", result.stderr)

    def test_valid_config_exits_zero_and_writes_output(self) -> None:
        """Verify a valid run exits zero and writes the output."""
        with tempfile.TemporaryDirectory() as directory_name:
            directory = Path(directory_name)
            output_path = directory / "maze.txt"
            config_path = self._write_config(directory, output_path)

            result = self._run(str(config_path))

            self.assertEqual(result.returncode, 0)
            self.assertEqual(result.stderr, "")
            self.assertTrue(output_path.is_file())
            self.assertTrue(
                output_path.read_text(encoding="utf-8").endswith("\n")
            )
        self.assertIn("=== A-Maze-ing ===", result.stdout)

    def test_too_small_maze_reports_pattern_error_and_succeeds(self) -> None:
        """Verify a small maze reports the 42 error but still runs."""
        with tempfile.TemporaryDirectory() as directory_name:
            directory = Path(directory_name)
            output_path = directory / "maze.txt"
            config_path = self._write_config(
                directory,
                output_path,
                width=6,
                height=5,
            )

            result = self._run(str(config_path))

            self.assertEqual(result.returncode, 0)
            self.assertIn(
                "Error: The maze is too small to display the 42 pattern",
                result.stderr,
            )
            self.assertNotIn("Traceback", result.stderr)
            self.assertTrue(output_path.is_file())

    def _generate_with_tty(
        self,
        interactive: bool,
        width: int = 10,
    ) -> str:
        """Generate a maze and return its combined terminal output."""
        output = io.StringIO()
        with tempfile.TemporaryDirectory() as directory_name:
            directory = Path(directory_name)
            config_path = self._write_config(
                directory,
                directory / "maze.txt",
                width=width,
            )
            with (
                patch(
                    "terminal_ui.TerminalUI.terminal_is_interactive",
                    return_value=interactive,
                ),
                patch("builtins.input", side_effect=["q"]),
                redirect_stdout(output),
                redirect_stderr(output),
            ):
                generate_maze(parse_config(str(config_path)))
        return output.getvalue()

    def test_interactive_run_clears_screen_before_maze(self) -> None:
        """Verify a TTY run clears the screen before the first view."""
        output = self._generate_with_tty(interactive=True)

        self.assertTrue(output.startswith(CLEAR_SCREEN))
        self.assertEqual(output.count(CLEAR_SCREEN), 1)

    def test_non_interactive_run_does_not_clear_screen(self) -> None:
        """Verify piped output contains no clear-screen sequence."""
        output = self._generate_with_tty(interactive=False)

        self.assertNotIn(CLEAR_SCREEN, output)

    def test_pattern_error_is_printed_after_screen_clear(self) -> None:
        """Verify the clear does not hide the 42 pattern error."""
        output = self._generate_with_tty(interactive=True, width=6)

        self.assertLess(
            output.index(CLEAR_SCREEN),
            output.index("too small to display the 42 pattern"),
        )

    def test_keyboard_interrupt_exits_without_traceback(self) -> None:
        """Verify Ctrl+C during generation ends with a short message."""
        error_output = io.StringIO()
        with (
            patch.object(sys, "argv", ["a_maze_ing.py", "config.txt"]),
            patch(
                "maze_generator.parse_config",
                side_effect=KeyboardInterrupt,
            ),
            redirect_stderr(error_output),
        ):
            exit_code = main()

        self.assertEqual(exit_code, 130)
        self.assertIn("interrupted by user", error_output.getvalue())
        self.assertNotIn("Traceback", error_output.getvalue())


if __name__ == "__main__":
    unittest.main()
