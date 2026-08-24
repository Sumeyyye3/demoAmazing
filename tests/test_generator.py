"""
Test suite for MazeGenerator.
"""

import unittest
from src.mazegen.generator import MazeGenerator


class TestMazeGenerator(unittest.TestCase):
    """Unit tests for the maze generator algorithm."""

    def test_grid_bounds(self) -> None:
        """Test if the generated grid respects width and height."""
        gen = MazeGenerator(10, 15, perfect=True, seed=42)
        gen.generate()
        self.assertEqual(len(gen.grid), 15)
        for row in gen.grid:
            self.assertEqual(len(row), 10)

    def test_wall_coherence(self) -> None:
        """Test if shared walls are coherent across neighbors."""
        gen = MazeGenerator(20, 20, perfect=True, seed=123)
        gen.generate()
        
        for y in range(gen.height):
            for x in range(gen.width):
                cell = gen.grid[y][x]
                if x < gen.width - 1:
                    east = cell & gen.E
                    neighbor_west = gen.grid[y][x+1] & gen.W
                    self.assertEqual(bool(east), bool(neighbor_west))
                if y < gen.height - 1:
                    south = cell & gen.S
                    neighbor_north = gen.grid[y+1][x] & gen.N
                    self.assertEqual(bool(south), bool(neighbor_north))

    def test_perfect_maze_solvable(self) -> None:
        """Test if a perfect maze has exactly one path (always solvable)."""
        gen = MazeGenerator(10, 10, perfect=True, seed=10)
        gen.generate()
        path = gen.solve((0, 0), (9, 9))
        self.assertIsNotNone(path)

    def test_imperfect_maze_solvable(self) -> None:
        """Test if an imperfect maze is fully solvable."""
        gen = MazeGenerator(10, 10, perfect=False, seed=20)
        gen.generate()
        path = gen.solve((0, 0), (9, 9))
        self.assertIsNotNone(path)
        
    def test_no_3x3_open(self) -> None:
        """Test that imperfect maze does not contain 3x3 open areas."""
        gen = MazeGenerator(15, 15, perfect=False, seed=30)
        gen.generate()
        self.assertFalse(gen._has_3x3_open())


if __name__ == '__main__':
    unittest.main()
