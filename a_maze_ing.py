"""
Main executable for A-Maze-ing project.

Handles configuration parsing, maze generation, output saving, and terminal UI.
"""

import sys
import os
from typing import Dict, Any, Tuple, Optional
from src.mazegen.generator import MazeGenerator


class Colors:
    """Terminal color codes."""

    RESET = '\033[0m'
    WALLS = [
        '\033[37m',  # White
        '\033[31m',  # Red
        '\033[32m',  # Green
        '\033[34m',  # Blue
        '\033[33m',  # Yellow
        '\033[35m',  # Magenta
        '\033[36m'   # Cyan
    ]
    PATTERN = '\033[92m'  # Light green
    PATH = '\033[91m'     # Light red
    ENTRY = '\033[95m'    # Light magenta
    EXIT = '\033[96m'     # Light cyan


def parse_config(filepath: str) -> Dict[str, Any]:
    """
    Parse configuration file.

    Args:
        filepath: Path to the configuration file.

    Returns:
        Dictionary of parsed configuration values.
    """
    config: Dict[str, str] = {}
    if not os.path.exists(filepath):
        print(f"Error: Configuration file '{filepath}' not found.")
        sys.exit(1)
        
    try:
        with open(filepath, 'r') as f:
            for line in f:
                line = line.strip()
                if not line or line.startswith('#'):
                    continue
                if '=' not in line:
                    continue
                key, value = line.split('=', 1)
                config[key.strip()] = value.strip()
    except Exception as e:
        print(f"Error reading configuration file: {e}")
        sys.exit(1)

    mandatory = ['WIDTH', 'HEIGHT', 'ENTRY', 'EXIT', 'OUTPUT_FILE', 'PERFECT']
    for key in mandatory:
        if key not in config:
            print(f"Error: Missing mandatory key '{key}' in config.")
            sys.exit(1)

    parsed_config: Dict[str, Any] = {}
    try:
        parsed_config['WIDTH'] = int(config['WIDTH'])
        parsed_config['HEIGHT'] = int(config['HEIGHT'])
        
        entry_parts = config['ENTRY'].split(',')
        parsed_config['ENTRY'] = (int(entry_parts[0]), int(entry_parts[1]))
        
        exit_parts = config['EXIT'].split(',')
        parsed_config['EXIT'] = (int(exit_parts[0]), int(exit_parts[1]))
        
        parsed_config['OUTPUT_FILE'] = config['OUTPUT_FILE']
        parsed_config['PERFECT'] = config['PERFECT'].lower() in ('true', '1', 'yes')
        
        if 'SEED' in config:
            parsed_config['SEED'] = int(config['SEED'])
        else:
            parsed_config['SEED'] = None
    except ValueError as e:
        print(f"Error: Invalid value format in config: {e}")
        sys.exit(1)

    if parsed_config['WIDTH'] < 5 or parsed_config['HEIGHT'] < 5:
        print("Error: Minimum maze size is 5x5.")
        sys.exit(1)

    def is_valid_pos(pos: Tuple[int, int]) -> bool:
        return (0 <= pos[0] < parsed_config['WIDTH'] and 
                0 <= pos[1] < parsed_config['HEIGHT'])

    if not is_valid_pos(parsed_config['ENTRY']):
        print("Error: ENTRY coordinates out of bounds.")
        sys.exit(1)
    if not is_valid_pos(parsed_config['EXIT']):
        print("Error: EXIT coordinates out of bounds.")
        sys.exit(1)
    if parsed_config['ENTRY'] == parsed_config['EXIT']:
        print("Error: ENTRY and EXIT must be different.")
        sys.exit(1)

    return parsed_config


def save_maze(
    generator: MazeGenerator,
    filepath: str,
    entry: Tuple[int, int],
    exit_pos: Tuple[int, int],
    path: Optional[str]
) -> None:
    """
    Save the maze to the specified file in hexadecimal format.

    Args:
        generator: The generated maze object.
        filepath: Output file path.
        entry: The starting coordinate.
        exit_pos: The ending coordinate.
        path: The shortest path string.
    """
    try:
        with open(filepath, 'w') as f:
            for row in generator.grid:
                f.write(''.join(f"{cell:x}" for cell in row) + '\n')
            f.write('\n')
            f.write(f"{entry[0]},{entry[1]}\n")
            f.write(f"{exit_pos[0]},{exit_pos[1]}\n")
            if path is not None:
                f.write(path + '\n')
            else:
                f.write('No path found\n')
    except IOError as e:
        print(f"Error saving maze to file: {e}")


def render_maze(
    generator: MazeGenerator,
    entry: Tuple[int, int],
    exit_pos: Tuple[int, int],
    path: Optional[str],
    show_path: bool,
    wall_color_idx: int
) -> None:
    """
    Render the maze in terminal ASCII.

    Args:
        generator: The MazeGenerator instance.
        entry: Entry coordinates.
        exit_pos: Exit coordinates.
        path: Shortest path string.
        show_path: Whether to highlight the path.
        wall_color_idx: The current wall color index.
    """
    wall_color = Colors.WALLS[wall_color_idx]
    
    char_dir = {'N': generator.N, 'E': generator.E, 'S': generator.S, 'W': generator.W}
    path_cells_set = set()
    if show_path and path is not None:
        cx, cy = entry
        path_cells_set.add((cx, cy))
        for move in path:
            d = char_dir[move]
            cx += generator.DX[d]
            cy += generator.DY[d]
            path_cells_set.add((cx, cy))

    # Get pattern cells directly to render them special
    pattern_cells = generator._embed_42()

    print(wall_color + "+" + "---+" * generator.width + Colors.RESET)
    
    for y in range(generator.height):
        row_str = wall_color + "|" + Colors.RESET
        for x in range(generator.width):
            cell = generator.grid[y][x]
            content = "   "
            if (x, y) == entry:
                content = Colors.ENTRY + " E " + Colors.RESET
            elif (x, y) == exit_pos:
                content = Colors.EXIT + " X " + Colors.RESET
            elif (x, y) in pattern_cells:
                content = Colors.PATTERN + "###" + Colors.RESET
            elif (x, y) in path_cells_set:
                content = Colors.PATH + " . " + Colors.RESET
                
            east_wall = wall_color + "|" + Colors.RESET if (cell & generator.E) else " "
            row_str += content + east_wall
        print(row_str)
        
        bottom_str = wall_color + "+" + Colors.RESET
        for x in range(generator.width):
            cell = generator.grid[y][x]
            south_wall = wall_color + "---" + Colors.RESET if (cell & generator.S) else "   "
            bottom_str += south_wall + wall_color + "+" + Colors.RESET
        print(bottom_str)


def main() -> None:
    """Main entry point."""
    if len(sys.argv) != 2:
        print("Usage: python3 a_maze_ing.py <config.txt>")
        sys.exit(1)

    config = parse_config(sys.argv[1])
    
    generator = MazeGenerator(
        width=config['WIDTH'],
        height=config['HEIGHT'],
        perfect=config['PERFECT'],
        seed=config['SEED']
    )
    generator.generate()
    path = generator.solve(config['ENTRY'], config['EXIT'])
    
    save_maze(
        generator,
        config['OUTPUT_FILE'],
        config['ENTRY'],
        config['EXIT'],
        path
    )
    
    show_path = False
    wall_color_idx = 0
    
    while True:
        render_maze(
            generator, config['ENTRY'], config['EXIT'], path, show_path, wall_color_idx
        )
        print("\n=== A-Maze-ing ===")
        print("1. Re-generate a new maze")
        print("2. Show / Hide the shortest path")
        print("3. Rotate the wall colours")
        print("4. Quit")
        
        try:
            choice = input("Choice? (1-4): ").strip()
        except EOFError:
            break
            
        if choice == '1':
            generator = MazeGenerator(
                width=config['WIDTH'],
                height=config['HEIGHT'],
                perfect=config['PERFECT'],
                seed=None
            )
            generator.generate()
            path = generator.solve(config['ENTRY'], config['EXIT'])
            save_maze(
                generator,
                config['OUTPUT_FILE'],
                config['ENTRY'],
                config['EXIT'],
                path
            )
        elif choice == '2':
            show_path = not show_path
        elif choice == '3':
            wall_color_idx = (wall_color_idx + 1) % len(Colors.WALLS)
        elif choice == '4':
            break
        else:
            print("Invalid choice. Please enter 1-4.")


if __name__ == '__main__':
    main()
