from typing import Any
from random import randint,choice


Config = dict[str, Any]
Coordinate = tuple[int, int]

FORTY_TWO_COORDINATES: set[Coordinate] = {
    (0, 0), (0, 1), (0, 2),
    (1, 2),
    (2, 2), (2, 3), (2, 4),
    (4, 0), (5, 0), (6, 0),
    (6, 1),
    (6, 2), (5, 2), (4, 2),
    (4, 3),
    (4, 4), (5, 4), (6, 4),
}


class Cell:
    def __init__(self,x,y,walls):
        self.x = x
        self.y = y
        self.walls = walls
        self.is_visited = False

class Maze:
    def __init__(self,width,height,entry,exit,output_file,perfect):
        self.width = width
        self.height = height
        self.entry = entry
        self.exit = exit
        self.output_file = output_file
        self.perfect = perfect
        self.grid = self.ft_create_closed_grid()

    def get_forty_two_cells(self) -> set[Coordinate]:
        pattern_width = 7
        pattern_height = 5

        if self.width < pattern_width or self.height < pattern_height:
            print("Warning: The maze is too small to display the 42 pattern.")
            return set()

        start_x = (self.width - pattern_width) // 2
        start_y = (self.height - pattern_height) // 2

        return {
            (start_x + x, start_y + y)
            for x, y in FORTY_TWO_COORDINATES
        }

    def ft_seperate_forty_two_cells(self):
        forty_two_cells = list(self.get_forty_two_cells())
        for i in forty_two_cells:
            self.grid[i[1]][i[0]].is_visited = True
            

    def ft_create_closed_grid(self):
        return [[Cell(i,j,15) for i in range(self.width)] for j in range(self.height)]

    def render_ascii(self
    ) -> str:
        if not self.grid or not self.grid[0]:
            return ""

        forty_two_cells = self.get_forty_two_cells()

        lines: list[str] = []

        for y, row in enumerate(self.grid):
            north_line: list[str] = []
            cell_line: list[str] = []

            for x, walls in enumerate(row):
                north_wall = "---" if walls.walls & 1 else "   "
                west_wall = "|" if walls.walls & 8 else " "

                north_line.append(f"+{north_wall}")
                cell_line.append(west_wall)

                coordinate = (x, y)
                if coordinate in forty_two_cells:
                    content = "###"
                elif coordinate == self.entry:
                    content = " E "
                elif coordinate == self.exit:
                    content = " X "
                else:
                    content = "   "

                cell_line.append(content)

            north_line.append("+")
            east_wall = "|" if row[-1].walls & 2 else " "
            cell_line.append(east_wall)

            lines.append("".join(north_line))
            lines.append("".join(cell_line))

        south_line: list[str] = []
        for walls in self.grid[-1]:
            south_wall = "---" if walls.walls & 4 else "   "
            south_line.append(f"+{south_wall}")
        south_line.append("+")
        lines.append("".join(south_line))

        return "\n".join(lines)


    def ft_around_vertex(self,cell:Cell):
        neighbours = []
        if 0 < cell.x:
            neighbours.append((cell.x - 1,cell.y))
        if cell.x < self.width - 1:
            neighbours.append((cell.x + 1,cell.y))
        if 0 < cell.y:
            neighbours.append((cell.x , cell.y - 1))
        if cell.y < self.height - 1:
            neighbours.append((cell.x,cell.y + 1))
        return neighbours

    def ft_check_visited(self,lst:list):
        not_visited = []
        for i in lst:
            if self.grid[i[1]][i[0]].is_visited == False:
                not_visited.append(i)
        return not_visited


    def ft_wall_breaker(self,current_cell:Cell, next_cell:Cell):
        breaker_dict = {(1,0):(2,8),(-1,0):(8,2),
                        (0,1):(4,1),(0,-1):(1,4)}
        diff_y = next_cell.y - current_cell.y
        diff_x = next_cell.x - current_cell.x
        wall_break = breaker_dict[(diff_x,diff_y)]
        current_cell.walls = current_cell.walls & ~wall_break[0]
        next_cell.walls = next_cell.walls & ~wall_break[1]



    def ft_dfs_alg(self):
        start_x = randint(0,self.width - 1)
        start_y = randint(0,self.height - 1)
        self.ft_seperate_forty_two_cells()

        while self.grid[start_y][start_x].is_visited:
            start_x = randint(0,self.width - 1)
            start_y = randint(0,self.height - 1)
        
        stack = []
        start_cell = self.grid[start_y][start_x]
        start_cell.is_visited = True
        stack.append(start_cell)
        while stack:
            current_point = stack[-1]
            neighbours = self.ft_around_vertex(current_point)
            neighbours = self.ft_check_visited(neighbours)
            if neighbours:
                next_x, next_y = choice(neighbours)
                next_point = self.grid[next_y][next_x]
                stack.append(next_point)
                next_point.is_visited = True
                self.ft_wall_breaker(current_point,next_point)
            else:
                stack.pop()


    def ft_output_file(self):
        empty_str = ""
        with open(self.output_file,"w") as file:
            for i in range(self.height):
                for j in range(self.width):
                    empty_str += f"{self.grid[i][j].walls:x}"
                empty_str += "\n"
            file.write(empty_str)
            file.write("\n\n")
            file.write(str(self.entry) + "  # entry (x,y)\n")
            file.write(str(self.exit) + "   # exit (x,y)\n")



        


    def display_maze(self) -> None:
        self.ft_dfs_alg()
        maze_text = self.render_ascii()

        print(maze_text)
        print("\nE: Entry,\nX: Exit,\n###: Closed 42 cell")
        print("=== A-Maze-ing ===\n")







if __name__ == "__main__":
    maze = Maze(5,5,(0,0),(19,14),"maze.txt",True)
    grid = maze.grid
    maze.ft_output_file()
    maze.display_maze()




