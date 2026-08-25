import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
ENTRY_POINT = PROJECT_ROOT / "a_maze_ing.py"


class CLITests(unittest.TestCase):
    """Test real command-line exit codes and user-facing error handling."""

    def _run(self, *arguments: str) -> subprocess.CompletedProcess[str]:
        """Run the public CLI in a captured non-interactive subprocess."""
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
    ) -> Path:
        """Write and return a minimal valid CLI configuration file."""
        config_path = directory / "config.txt"
        content = (
            "WIDTH=6\n"
            "HEIGHT=5\n"
            "ENTRY=0,0\n"
            "EXIT=5,4\n"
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
        """Assert a failed CLI process reports an error without traceback."""
        self.assertNotEqual(result.returncode, 0)
        self.assertTrue(result.stderr.strip())
        self.assertNotIn("Traceback", result.stderr)

    def test_missing_argument_returns_usage_error(self) -> None:
        """Verify invocation without config exits non-zero with usage."""
        result = self._run()

        self.assert_clean_error(result)
        self.assertIn("Usage:", result.stderr)

    def test_missing_config_file_returns_clean_error(self) -> None:
        """Verify a missing config path exits non-zero without traceback."""
        result = self._run("/tmp/a-maze-ing-missing-config.txt")

        self.assert_clean_error(result)
        self.assertIn("not found", result.stderr)

    def test_bad_config_syntax_returns_clean_error(self) -> None:
        """Verify malformed config syntax produces a controlled failure."""
        with tempfile.TemporaryDirectory() as directory_name:
            directory = Path(directory_name)
            config_path = directory / "bad-config.txt"
            config_path.write_text("WIDTH\n", encoding="utf-8")

            result = self._run(str(config_path))

        self.assert_clean_error(result)
        self.assertIn("Error reading configuration", result.stderr)

    def test_output_write_error_returns_clean_error(self) -> None:
        """Verify an invalid output target is reported without traceback."""
        with tempfile.TemporaryDirectory() as directory_name:
            directory = Path(directory_name)
            config_path = self._write_config(directory, directory)

            result = self._run(str(config_path))

        self.assert_clean_error(result)
        self.assertIn("Error:", result.stderr)

    def test_valid_config_exits_zero_and_writes_output(self) -> None:
        """Verify the public CLI succeeds and creates its requested output."""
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


if __name__ == "__main__":
    unittest.main()
