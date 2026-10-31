"""Render a maze in the terminal and handle user interactions.

Display:
    The maze is drawn in ASCII by ``MazeGenerator.render_ascii``:
    ``E`` entry, ``X`` exit, ``...`` shortest path and ``###``
    the closed "42" cells. Walls are coloured with ANSI codes
    when stdout is a terminal; ``NO_COLOR`` or ``TERM=dumb``
    turn colours off.

Commands (read only when stdin and stdout are a terminal):
    P    show or hide the shortest path
    R    regenerate with a new seed and rewrite the output file
    C    switch to the next wall colour
    Q    quit; Ctrl+D and Ctrl+C also quit cleanly

The screen is cleared before each redraw. The seeds used by ``R``
come from a generator seeded with the first seed, so the same
start seed always gives the same sequence of mazes.
"""

import os
import re
import sys
from random import Random

from mazegen import MazeGenerator

ANSI_RESET = "\033[0m"
CLEAR_SCREEN = "\033[2J\033[H"
WALL_COLOURS = (
    ("white", "\033[37m"),
    ("red", "\033[31m"),
    ("green", "\033[32m"),
    ("yellow", "\033[33m"),
    ("blue", "\033[34m"),
    ("magenta", "\033[35m"),
    ("cyan", "\033[36m"),
)


class TerminalUI:
    """Manage terminal presentation state for one generated maze.

    Attributes:
        maze: Maze that is displayed and regenerated.
        show_solution: Whether the shortest path is drawn.
        seed_stream: Random source for the seeds used by ``R``.
        colour_enabled: Whether walls use ANSI colours.
        wall_colour_index: Index of the colour in ``WALL_COLOURS``.
        interactive: Whether commands are read from the user.
    """

    def __init__(
        self,
        maze: MazeGenerator,
        show_solution: bool = True,
        colour_enabled: bool | None = None,
        interactive: bool | None = None,
    ) -> None:
        """Initialize the UI with its maze and path visibility state.

        Args:
            maze: Generated maze to display.
            show_solution: Show the shortest path at start.
            colour_enabled: Use ANSI colours; ``None`` detects it.
            interactive: Read commands; ``None`` detects a TTY.
        """
        self.maze = maze
        self.show_solution = show_solution
        self.seed_stream = Random(maze.seed)
        self.colour_enabled = (
            self._terminal_supports_colour()
            if colour_enabled is None
            else colour_enabled
        )
        self.wall_colour_index = 0
        self.interactive = (
            self.terminal_is_interactive()
            if interactive is None
            else interactive
        )

    @staticmethod
    def terminal_is_interactive() -> bool:
        """Return whether stdin and stdout are both a TTY.

        Returns:
            True if the program runs in an interactive terminal.
        """
        return sys.stdin.isatty() and sys.stdout.isatty()

    @staticmethod
    def _terminal_supports_colour() -> bool:
        """Return whether stdout supports ANSI colour output.

        Returns:
            True if ANSI colour codes can be printed.
        """
        return (
            sys.stdout.isatty()
            and os.environ.get("TERM") != "dumb"
            and "NO_COLOR" not in os.environ
        )

    @property
    def wall_colour(self) -> str:
        """Return the name of the currently selected wall colour."""
        return WALL_COLOURS[self.wall_colour_index][0]

    def render_maze(self) -> str:
        """Return the maze rendered with the current path state.

        Returns:
            The maze text, with coloured walls when enabled.
        """
        maze_text = self.maze.render_ascii(
            show_solution=self.show_solution,
        )
        if not self.colour_enabled:
            return maze_text
        colour_code = WALL_COLOURS[self.wall_colour_index][1]
        return re.sub(
            r"[+|\-]+",
            lambda match: f"{colour_code}{match.group(0)}{ANSI_RESET}",
            maze_text,
        )

    def render(self) -> str:
        """Return the complete terminal view and command hint.

        Returns:
            The maze followed by the legend and the commands.
        """
        legend = (
            "E: Entry,\n"
            "X: Exit,\n"
            "...: Shortest path,\n"
            "###: Closed 42 cell\n"
            "P: Show/hide shortest path\n"
            "R: Regenerate with a new seed\n"
            "C: Change wall colour\n"
            "Q: Quit\n"
            f"Wall colour: {self.wall_colour}\n"
            f"Seed: {self.maze.seed}\n"
            "=== A-Maze-ing ==="
        )
        return f"{self.render_maze()}\n\n{legend}"

    def display(self) -> None:
        """Print the complete terminal view."""
        print(self.render())

    @staticmethod
    def clear_screen() -> None:
        """Clear the terminal and move the cursor to the top-left."""
        print(CLEAR_SCREEN, end="", flush=True)

    def toggle_path(self) -> bool:
        """Invert and return the shortest-path visibility state.

        Returns:
            True if the path is now shown.
        """
        self.show_solution = not self.show_solution
        return self.show_solution

    def regenerate(self) -> int:
        """Regenerate the current maze with a new session-local seed.

        Returns:
            The new seed.
        """
        new_seed = self.seed_stream.getrandbits(64)
        while new_seed == self.maze.seed:
            new_seed = self.seed_stream.getrandbits(64)
        self.maze.seed = new_seed
        self.maze.generate()
        self.maze.write_output()
        return new_seed

    def cycle_wall_colour(self) -> str:
        """Select and return the next available ANSI wall colour.

        Returns:
            The name of the new wall colour.
        """
        self.wall_colour_index = (
            self.wall_colour_index + 1
        ) % len(WALL_COLOURS)
        return self.wall_colour

    def handle_command(self, command: str) -> bool:
        """Handle one UI command and report whether it was accepted.

        Args:
            command: User input such as ``"p"``, ``"r"`` or ``"c"``.

        Returns:
            True if the command was recognised and applied.
        """
        normalized = command.strip().lower()
        if normalized == "p":
            self.toggle_path()
            return True
        if normalized == "r":
            self.regenerate()
            return True
        if normalized == "c":
            self.cycle_wall_colour()
            return True
        return False

    def interaction_loop(self) -> None:
        """Read and apply commands in an interactive TTY session."""
        if not self.interactive:
            return
        while True:
            try:
                command = input("Command [P/R/C/Q]: ").strip().lower()
            except (EOFError, KeyboardInterrupt):
                print()
                return
            if command == "q":
                return
            if self.handle_command(command):
                self.clear_screen()
                self.display()
            else:
                print("Unknown command. Use P, R, C, or Q.")
