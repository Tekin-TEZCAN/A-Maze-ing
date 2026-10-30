"""Tests for the hexadecimal output file format."""

import io
import re
import tempfile
import unittest
from collections import deque
from contextlib import redirect_stdout
from pathlib import Path

from mazegen import Coordinate, MazeGenerator


class OutputFormatTests(unittest.TestCase):
    """Test exact hexadecimal grid and shortest-path footer serialization."""

    def _write_output(self) -> tuple[MazeGenerator, str]:
        """Generate one maze and return its serialized UTF-8 content."""
        with tempfile.TemporaryDirectory() as directory:
            output_path = Path(directory) / "maze.txt"
            with redirect_stdout(io.StringIO()):
                maze = MazeGenerator(
                    width=12,
                    height=10,
                    entry=(0, 0),
                    exit=(11, 9),
                    output_file=str(output_path),
                    perfect=False,
                    seed=42,
                )
                maze.generate()
                maze.write_output()
            content = output_path.read_text(encoding="utf-8")
        return maze, content

    @staticmethod
    def _parse_grid(lines: list[str], height: int) -> list[list[int]]:
        """Convert serialized hexadecimal rows back to integer wall masks."""
        return [
            [int(character, 16) for character in line]
            for line in lines[:height]
        ]

    @staticmethod
    def _neighbours(
        grid: list[list[int]],
        coordinate: Coordinate,
    ) -> list[Coordinate]:
        """Return coherent open neighbours from a serialized wall grid."""
        height = len(grid)
        width = len(grid[0])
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
            if not (0 <= next_x < width and 0 <= next_y < height):
                continue
            if (
                not grid[y][x] & wall
                and not grid[next_y][next_x] & opposite
            ):
                neighbours.append((next_x, next_y))
        return neighbours

    def _shortest_distance(
        self,
        grid: list[list[int]],
        entry: Coordinate,
        exit_point: Coordinate,
    ) -> int:
        """Return an independent BFS distance over serialized wall masks."""
        distances = {entry: 0}
        queue: deque[Coordinate] = deque([entry])
        while queue:
            current = queue.popleft()
            if current == exit_point:
                return distances[current]
            for neighbour in self._neighbours(grid, current):
                if neighbour not in distances:
                    distances[neighbour] = distances[current] + 1
                    queue.append(neighbour)
        raise AssertionError("serialized exit is unreachable")

    def test_exact_line_layout_and_final_newline(self) -> None:
        """Verify grid, blank separator, footer lines, and final newline."""
        maze, content = self._write_output()
        lines = content.splitlines()

        self.assertTrue(content.endswith("\n"))
        self.assertEqual(len(lines), maze.height + 4)
        self.assertEqual(lines[maze.height], "")
        self.assertEqual(lines[maze.height + 1], "0,0")
        self.assertEqual(lines[maze.height + 2], "11,9")
        self.assertRegex(lines[maze.height + 3], r"^[NESW]*$")

    def test_grid_uses_one_uppercase_hex_digit_per_cell(self) -> None:
        """Verify row sizes, hexadecimal alphabet, and serialized bitmasks."""
        maze, content = self._write_output()
        grid_lines = content.splitlines()[:maze.height]

        self.assertTrue(all(len(line) == maze.width for line in grid_lines))
        self.assertTrue(
            all(re.fullmatch(r"[0-9A-F]+", line) for line in grid_lines)
        )
        expected = [
            [cell.walls for cell in row]
            for row in maze.grid
        ]
        self.assertEqual(self._parse_grid(grid_lines, maze.height), expected)

    def test_footer_path_is_valid_and_bfs_shortest(self) -> None:
        """Verify every saved direction and its independent BFS distance."""
        maze, content = self._write_output()
        lines = content.splitlines()
        grid = self._parse_grid(lines, maze.height)
        directions = lines[maze.height + 3]
        steps = {
            "N": (0, -1),
            "E": (1, 0),
            "S": (0, 1),
            "W": (-1, 0),
        }
        current = maze.entry
        for direction in directions:
            delta_x, delta_y = steps[direction]
            next_cell = (current[0] + delta_x, current[1] + delta_y)
            self.assertIn(next_cell, self._neighbours(grid, current))
            current = next_cell

        self.assertEqual(current, maze.exit)
        self.assertEqual(
            len(directions),
            self._shortest_distance(grid, maze.entry, maze.exit),
        )


if __name__ == "__main__":
    unittest.main()
