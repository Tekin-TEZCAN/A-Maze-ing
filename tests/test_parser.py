"""Tests for configuration file parsing and validation."""

import io
import tempfile
import unittest
from contextlib import redirect_stderr
from pathlib import Path

from parser import Config, parse_config


class ParserTests(unittest.TestCase):
    """Test configuration grammar, conversion, and validation edge cases."""

    def _parse(self, content: str) -> Config:
        """Parse config text through a temporary UTF-8 file."""
        with tempfile.TemporaryDirectory() as directory_name:
            config_path = Path(directory_name) / "config.txt"
            config_path.write_text(content, encoding="utf-8")
            return parse_config(str(config_path))

    def _assert_parse_error(self, content: str, message: str) -> None:
        """Assert invalid config exits with code one and a clean message."""
        error_output = io.StringIO()
        with redirect_stderr(error_output):
            with self.assertRaises(SystemExit) as raised:
                self._parse(content)

        self.assertEqual(raised.exception.code, 1)
        self.assertIn(message, error_output.getvalue())
        self.assertNotIn("Traceback", error_output.getvalue())

    @staticmethod
    def _valid_config(**changes: str) -> str:
        """Return valid config text after applying selected string values."""
        values = {
            "WIDTH": "8",
            "HEIGHT": "6",
            "ENTRY": "0,0",
            "EXIT": "7,5",
            "OUTPUT_FILE": "maze.txt",
            "PERFECT": "False",
            "SEED": "42",
        }
        values.update(changes)
        return "".join(f"{key}={value}\n" for key, value in values.items())

    def test_comments_whitespace_and_types_are_parsed(self) -> None:
        """Verify ignored lines, trimmed values, and typed conversions."""
        content = (
            "\n# default maze\n"
            " WIDTH = 8 \n"
            "HEIGHT=6\n"
            "ENTRY = 0, 0\n"
            "EXIT=7,5\n"
            "OUTPUT_FILE = maze.txt\n"
            "PERFECT=False\n"
            "SEED=42\n"
            "ALGORITHM=DFS\n"
        )

        config = self._parse(content)

        self.assertEqual(config["WIDTH"], 8)
        self.assertEqual(config["HEIGHT"], 6)
        self.assertEqual(config["ENTRY"], (0, 0))
        self.assertEqual(config["EXIT"], (7, 5))
        self.assertIs(config["PERFECT"], False)
        self.assertEqual(config.get("SEED"), 42)
        self.assertEqual(config.get("ALGORITHM"), "DFS")

    def test_utf8_byte_order_mark_is_ignored(self) -> None:
        """Verify a BOM written by some editors does not hide WIDTH."""
        with tempfile.TemporaryDirectory() as directory_name:
            config_path = Path(directory_name) / "config.txt"
            config_path.write_text(
                self._valid_config(),
                encoding="utf-8-sig",
            )
            config = parse_config(str(config_path))

        self.assertEqual(config["WIDTH"], 8)

    def test_output_file_cannot_overwrite_config(self) -> None:
        """Verify the configuration file is never used as the output."""
        with tempfile.TemporaryDirectory() as directory_name:
            config_path = Path(directory_name) / "config.txt"
            config_path.write_text(
                self._valid_config(OUTPUT_FILE=str(config_path)),
                encoding="utf-8",
            )
            error_output = io.StringIO()
            with redirect_stderr(error_output):
                with self.assertRaises(SystemExit) as raised:
                    parse_config(str(config_path))

        self.assertEqual(raised.exception.code, 1)
        self.assertIn(
            "OUTPUT_FILE cannot be the configuration file",
            error_output.getvalue(),
        )

    def test_each_required_key_is_enforced(self) -> None:
        """Verify omission of any mandatory key causes a clean failure."""
        required = (
            "WIDTH",
            "HEIGHT",
            "ENTRY",
            "EXIT",
            "OUTPUT_FILE",
            "PERFECT",
        )
        for missing in required:
            with self.subTest(missing=missing):
                content = "".join(
                    line
                    for line in self._valid_config().splitlines(keepends=True)
                    if not line.startswith(f"{missing}=")
                )
                self._assert_parse_error(content, "Missing required keys")

    def test_duplicate_empty_and_malformed_keys_are_rejected(self) -> None:
        """Verify invalid KEY=VALUE grammar is rejected before conversion."""
        cases = (
            (self._valid_config() + "WIDTH=9\n", "duplicate"),
            ("=value\n" + self._valid_config(), "key cannot be empty"),
            ("MALFORMED\n" + self._valid_config(), "not in KEY=VALUE format"),
        )
        for content, message in cases:
            with self.subTest(message=message):
                self._assert_parse_error(content, message)

    def test_invalid_numeric_values_are_rejected(self) -> None:
        """Verify integer fields reject text and out-of-range dimensions."""
        cases = (
            ({"WIDTH": "wide"}, "invalid literal"),
            ({"HEIGHT": "0"}, "HEIGHT must be a positive integer"),
            ({"WIDTH": "-1"}, "WIDTH must be a positive integer"),
            ({"SEED": "random"}, "invalid literal"),
            ({"WIDTH": "1001"}, "WIDTH must be at most 1000"),
            ({"HEIGHT": "100000"}, "HEIGHT must be at most 1000"),
        )
        for changes, message in cases:
            with self.subTest(changes=changes):
                self._assert_parse_error(
                    self._valid_config(**changes),
                    message,
                )

    def test_invalid_coordinate_formats_are_rejected(self) -> None:
        """Verify coordinates contain exactly two integer components."""
        cases = (
            ({"ENTRY": "0"}, "ENTRY must be in x,y format"),
            ({"ENTRY": "0,1,2"}, "ENTRY must be in x,y format"),
            ({"EXIT": "x,5"}, "EXIT coordinates must be integers"),
        )
        for changes, message in cases:
            with self.subTest(changes=changes):
                self._assert_parse_error(
                    self._valid_config(**changes),
                    message,
                )

    def test_coordinate_bounds_and_distinctness_are_enforced(self) -> None:
        """Verify entry and exit remain in bounds and different."""
        cases = (
            ({"ENTRY": "-1,0"}, "ENTRY is outside"),
            ({"EXIT": "8,5"}, "EXIT is outside"),
            ({"EXIT": "0,0"}, "must be different"),
        )
        for changes, message in cases:
            with self.subTest(changes=changes):
                self._assert_parse_error(
                    self._valid_config(**changes),
                    message,
                )

    def test_perfect_and_output_values_are_strict(self) -> None:
        """Verify boolean spelling and non-empty output filename rules."""
        cases = (
            ({"PERFECT": "true"}, "PERFECT must be True or False"),
            ({"PERFECT": "1"}, "PERFECT must be True or False"),
            ({"OUTPUT_FILE": ""}, "OUTPUT_FILE cannot be empty"),
        )
        for changes, message in cases:
            with self.subTest(changes=changes):
                self._assert_parse_error(
                    self._valid_config(**changes),
                    message,
                )

    def test_non_perfect_dimensions_must_allow_two_loops(self) -> None:
        """Verify too-small non-perfect dimensions are rejected."""
        content = self._valid_config(
            WIDTH="2",
            HEIGHT="2",
            EXIT="1,1",
            PERFECT="False",
        )

        self._assert_parse_error(content, "cannot provide two loops")


if __name__ == "__main__":
    unittest.main()
