from cell import MazeGenerator


class TerminalUI:
    """Manage terminal presentation state for one generated maze."""

    def __init__(
        self,
        maze: MazeGenerator,
        show_solution: bool = True,
    ) -> None:
        """Initialize the UI with its maze and path visibility state."""
        self.maze = maze
        self.show_solution = show_solution

    def render_maze(self) -> str:
        """Return the maze rendered with the current visibility state."""
        return self.maze.render_ascii(show_solution=self.show_solution)

    def render(self) -> str:
        """Return the complete terminal view and command hint."""
        legend = (
            "E: Entry,\n"
            "X: Exit,\n"
            "...: Shortest path,\n"
            "###: Closed 42 cell\n"
            "P: Show/hide shortest path\n"
            "=== A-Maze-ing ==="
        )
        return f"{self.render_maze()}\n\n{legend}"

    def display(self) -> None:
        """Print the complete terminal view."""
        print(self.render())

    def toggle_path(self) -> bool:
        """Invert and return the shortest-path visibility state."""
        self.show_solution = not self.show_solution
        return self.show_solution

    def handle_command(self, command: str) -> bool:
        """Handle a path-toggle command and report whether it was accepted."""
        if command.strip().lower() != "p":
            return False
        self.toggle_path()
        return True
