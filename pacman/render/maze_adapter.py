from enum import IntFlag


class Wall(IntFlag):
    """Wall bits used by the A-Maze-ing package bitmasks."""
    NORTH = 1
    EAST = 2
    SOUTH = 4
    WEST = 8


def bitmask_to_grid(maze: list[list[int]]) -> list[list[bool]]:
    """Convert cell bitmasks into a grid where walls occupy their own cells.

    Args:
        maze: 2D array of bitmasks, one per cell.

    Returns:
        2D array where True means wall, of size (2h+1) x (2w+1).
    """
    w = len(maze[0])
    h = len(maze)
    rows = 2 * h + 1
    cols = 2 * w + 1
    wall_grid: list[list[bool]] = [
        [True for _ in range(cols)]
        for _ in range(rows)
        ]
    for y in range(h):
        for x in range(w):
            bitmask = maze[y][x]
            is_closed_cell = bitmask == 15
            wall_grid[2 * y + 1][2 * x + 1] = is_closed_cell
            wall_grid[2 * y][2 * x + 1] = bool(bitmask & Wall.NORTH)
            wall_grid[2 * y + 2][2 * x + 1] = bool(bitmask & Wall.SOUTH)
            wall_grid[2 * y + 1][2 * x + 2] = bool(bitmask & Wall.EAST)
            wall_grid[2 * y + 1][2 * x] = bool(bitmask & Wall.WEST)
    return wall_grid
