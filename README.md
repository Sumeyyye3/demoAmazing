*This project has been created as part of the 42 curriculum by 42student.*

# A-Maze-ing

A-Maze-ing is a Python project that generates perfect and imperfect mazes, solving them, and rendering them beautifully in the terminal.

## Description

This project provides a reusable maze generator (`mazegen`) capable of creating two types of mazes:
- **Perfect Mazes**: Uses Randomized Depth-First Search (Recursive Backtracker) to ensure exactly one path between the entry and exit.
- **Playable Boards**: Ensures full connectivity, minimal dead ends, open corners and center, and multiple routes, resembling a Pac-Man level.

It also embeds a special "42" pattern into the maze.

## Config Structure

The configuration file is a simple text file with `KEY=VALUE` pairs. Comments start with `#`.
- `WIDTH`: Width of the maze (cells).
- `HEIGHT`: Height of the maze (cells).
- `ENTRY`: Start coordinates as `x,y`.
- `EXIT`: End coordinates as `x,y`.
- `OUTPUT_FILE`: Path to save the hexadecimal wall representation.
- `PERFECT`: `True` for a perfect maze, `False` for a playable board.
- `SEED`: (Optional) integer seed for reproducible generation.

## Algorithm Selection Logic

- **Perfect Maze**: Randomized Recursive Backtracker is chosen for its simplicity and the nice winding paths it produces, perfect for a challenging single-path maze.
- **Playable Board**: We adapt the perfect maze by removing additional walls to create loops and explicitly removing dead ends.
- **Shortest Path**: Breadth-First Search (BFS) is used to guarantee the absolute shortest path between the entry and exit.

## Code Reusability

The `mazegen` package is completely standalone and reusable.
To use it in your project:
```python
from mazegen import MazeGenerator

gen = MazeGenerator(width=20, height=15, perfect=False, seed=42)
gen.generate()
path = gen.solve((0,0), (19,14))
```
It can be installed via pip: `pip install .`

## Instructions

- Install dependencies: `make install`
- Run the generator: `make run`
- Run in debug mode: `make debug`
- Lint the code: `make lint` or `make lint-strict`
- Clean up: `make clean`

## Team/Project Management

- **Roles**: This project was developed by a solo 42 student acting as a Principal Python Engineer.
- **Planning**: Started with the core algorithm implementation and type hints, moved to the interactive UI, and finished with packaging and testing.
- **Tools**: Developed in Python 3.10 with `flake8`, `mypy`, and `pytest`.
