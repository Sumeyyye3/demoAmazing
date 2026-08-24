"""
Maze generator module.

Provides the MazeGenerator class to generate and solve
perfect and imperfect mazes.
"""

import random
from typing import List, Tuple, Optional, Set
from collections import deque


class MazeGenerator:
    """
    Generator for A-Maze-ing project mazes.
    
    Handles creation of perfect and imperfect mazes, embedding '42' pattern,
    and finding the shortest path.
    """

    N: int = 1
    E: int = 2
    S: int = 4
    W: int = 8
    ALL_WALLS: int = 15

    DX: dict[int, int] = {N: 0, E: 1, S: 0, W: -1}
    DY: dict[int, int] = {N: -1, E: 0, S: 1, W: 0}
    OPPOSITE: dict[int, int] = {N: S, E: W, S: N, W: E}
    DIR_CHAR: dict[int, str] = {N: 'N', E: 'E', S: 'S', W: 'W'}

    def __init__(
        self,
        width: int,
        height: int,
        perfect: bool = False,
        seed: Optional[int] = None
    ) -> None:
        """
        Initialize the maze generator.

        Args:
            width: Width of the maze.
            height: Height of the maze.
            perfect: If True, generates a perfect maze (one path).
            seed: Optional seed for the random number generator.
        """
        self.width = width
        self.height = height
        self.perfect = perfect
        self.grid: List[List[int]] = [
            [self.ALL_WALLS for _ in range(width)] for _ in range(height)
        ]
        if seed is not None:
            random.seed(seed)

    def generate(self) -> None:
        """Generate the maze based on the configuration."""
        pattern_cells = self._embed_42()
        self._generate_perfect(pattern_cells)
        if not self.perfect:
            self._make_imperfect(pattern_cells)

    def _embed_42(self) -> Set[Tuple[int, int]]:
        """
        Embed the '42' pattern using fully closed cells.

        Returns:
            A set of (x, y) coordinates that belong to the '42' pattern.
        """
        pattern_cells: Set[Tuple[int, int]] = set()
        
        if self.width < 11 or self.height < 7:
            print("Warning: Maze size too small to embed '42' pattern.")
            return pattern_cells

        start_x = (self.width - 9) // 2
        start_y = (self.height - 5) // 2

        four = [
            (0, 0), (3, 0),
            (0, 1), (3, 1),
            (0, 2), (1, 2), (2, 2), (3, 2),
            (3, 3),
            (3, 4)
        ]

        two = [
            (0, 0), (1, 0), (2, 0), (3, 0),
            (3, 1),
            (0, 2), (1, 2), (2, 2), (3, 2),
            (0, 3),
            (0, 4), (1, 4), (2, 4), (3, 4)
        ]

        for dx, dy in four:
            pattern_cells.add((start_x + dx, start_y + dy))

        for dx, dy in two:
            pattern_cells.add((start_x + 5 + dx, start_y + dy))

        return pattern_cells

    def _generate_perfect(self, excluded: Set[Tuple[int, int]]) -> None:
        """
        Generate a perfect maze using recursive backtracking.

        Args:
            excluded: Set of cells (e.g. pattern) to not visit.
        """
        start_x, start_y = 0, 0
        while (start_x, start_y) in excluded:
            start_x += 1
            if start_x >= self.width:
                start_x = 0
                start_y += 1
                if start_y >= self.height:
                    return

        stack = [(start_x, start_y)]
        visited = {(start_x, start_y)} | excluded

        while stack:
            cx, cy = stack[-1]
            neighbors = []
            for d in [self.N, self.E, self.S, self.W]:
                nx, ny = cx + self.DX[d], cy + self.DY[d]
                if 0 <= nx < self.width and 0 <= ny < self.height:
                    if (nx, ny) not in visited:
                        neighbors.append((d, nx, ny))
            
            if neighbors:
                d, nx, ny = random.choice(neighbors)
                self.grid[cy][cx] &= ~d
                self.grid[ny][nx] &= ~self.OPPOSITE[d]
                visited.add((nx, ny))
                stack.append((nx, ny))
            else:
                stack.pop()
                
        # Handle disconnected components (in case excluded pattern blocks areas)
        for y in range(self.height):
            for x in range(self.width):
                if (x, y) not in visited:
                    # Carve a path to a visited cell if possible
                    self._carve_to_visited(x, y, visited, excluded)

    def _carve_to_visited(
        self, x: int, y: int, visited: Set[Tuple[int, int]],
        excluded: Set[Tuple[int, int]]
    ) -> None:
        """Helper to ensure full connectivity."""
        if (x, y) in excluded:
            return
        stack = [(x, y)]
        local_visited = {(x, y)}
        
        while stack:
            cx, cy = stack[-1]
            neighbors = []
            for d in [self.N, self.E, self.S, self.W]:
                nx, ny = cx + self.DX[d], cy + self.DY[d]
                if 0 <= nx < self.width and 0 <= ny < self.height and (nx, ny) not in excluded:
                    if (nx, ny) in visited:
                        self.grid[cy][cx] &= ~d
                        self.grid[ny][nx] &= ~self.OPPOSITE[d]
                        visited.update(local_visited)
                        return
                    if (nx, ny) not in local_visited:
                        neighbors.append((d, nx, ny))
            if neighbors:
                d, nx, ny = random.choice(neighbors)
                self.grid[cy][cx] &= ~d
                self.grid[ny][nx] &= ~self.OPPOSITE[d]
                local_visited.add((nx, ny))
                stack.append((nx, ny))
            else:
                stack.pop()

    def _make_imperfect(self, pattern: Set[Tuple[int, int]]) -> None:
        """
        Convert perfect maze into an imperfect Pac-Man playable board.

        Args:
            pattern: Set of cells to ignore (the '42' pattern).
        """
        removed_walls = 0
        target_loops = max(2, (self.width * self.height) // 20)
        
        attempts = 0
        while removed_walls < target_loops and attempts < target_loops * 10:
            attempts += 1
            cx = random.randint(1, self.width - 2)
            cy = random.randint(1, self.height - 2)
            if (cx, cy) in pattern:
                continue
                
            walls = []
            for d in [self.N, self.E, self.S, self.W]:
                if self.grid[cy][cx] & d:
                    nx, ny = cx + self.DX[d], cy + self.DY[d]
                    if 0 <= nx < self.width and 0 <= ny < self.height:
                        if (nx, ny) not in pattern:
                            walls.append((d, nx, ny))
            
            if walls:
                d, nx, ny = random.choice(walls)
                self.grid[cy][cx] &= ~d
                self.grid[ny][nx] &= ~self.OPPOSITE[d]
                
                if self._has_3x3_open():
                    self.grid[cy][cx] |= d
                    self.grid[ny][nx] |= self.OPPOSITE[d]
                else:
                    removed_walls += 1

        dead_ends_removed = True
        while dead_ends_removed:
            dead_ends_removed = False
            for y in range(self.height):
                for x in range(self.width):
                    if (x, y) in pattern:
                        continue
                    walls = self.grid[y][x]
                    wall_count = sum((walls >> i) & 1 for i in range(4))
                    if wall_count == 3:
                        possible_opens = []
                        for d in [self.N, self.E, self.S, self.W]:
                            if walls & d:
                                nx, ny = x + self.DX[d], y + self.DY[d]
                                if 0 <= nx < self.width and 0 <= ny < self.height:
                                    if (nx, ny) not in pattern:
                                        possible_opens.append((d, nx, ny))
                        if possible_opens:
                            d, nx, ny = random.choice(possible_opens)
                            self.grid[y][x] &= ~d
                            self.grid[ny][nx] &= ~self.OPPOSITE[d]
                            if self._has_3x3_open():
                                self.grid[y][x] |= d
                                self.grid[ny][nx] |= self.OPPOSITE[d]
                            else:
                                dead_ends_removed = True

    def _has_3x3_open(self) -> bool:
        """
        Check if there are any 3x3 open areas.
        
        Returns:
            True if a 3x3 area with NO internal walls exists.
        """
        for y in range(self.height - 2):
            for x in range(self.width - 2):
                is_open = True
                for i in range(3):
                    for j in range(3):
                        cx, cy = x + j, y + i
                        if j < 2 and (self.grid[cy][cx] & self.E):
                            is_open = False
                            break
                        if i < 2 and (self.grid[cy][cx] & self.S):
                            is_open = False
                            break
                    if not is_open:
                        break
                if is_open:
                    return True
        return False

    def solve(
        self, entry: Tuple[int, int], exit_pos: Tuple[int, int]
    ) -> Optional[str]:
        """
        Find the shortest path from entry to exit using BFS.

        Args:
            entry: (x, y) starting coordinates.
            exit_pos: (x, y) ending coordinates.

        Returns:
            A string of 'N', 'E', 'S', 'W' characters, or None if no path.
        """
        if entry == exit_pos:
            return ""

        queue: deque[Tuple[int, int, str]] = deque([(entry[0], entry[1], "")])
        visited = {entry}

        while queue:
            cx, cy, path = queue.popleft()
            
            if (cx, cy) == exit_pos:
                return path
                
            walls = self.grid[cy][cx]
            for d in [self.N, self.E, self.S, self.W]:
                if not (walls & d):
                    nx, ny = cx + self.DX[d], cy + self.DY[d]
                    if (nx, ny) not in visited:
                        visited.add((nx, ny))
                        queue.append((nx, ny, path + self.DIR_CHAR[d]))

        return None
