from mazegenerator import MazeGenerator
from dataclasses import dataclass


@dataclass
class Maze:
    player_spawn: tuple[int, int]
    ghost_spawns: list[tuple[int, int]]
    grid: list[list[int]]


class MazeGenerationError(Exception):
    pass


def generate_maze(width: int, height: int, seed: int) -> Maze:
    try:
        m = MazeGenerator(size=(width, height), entry_cell=(0, 0),
                          exit_cell=(-1, -1), perfect=False, seed=seed)
    except Exception as e:
        raise MazeGenerationError("Erreur generation") from e
    center_x = width // 2
    center_y = height // 2
    player_spawn: tuple[int, int] = (center_x, center_y)
    max_x = width - 1
    max_y = height - 1
    ghost_spawns: list[tuple[int, int]] = [(0, 0), (max_x, 0), (0, max_y),
                                           (max_x, max_y)]
    value = Maze(player_spawn, ghost_spawns, m.maze)
    return value


def get_pacgum_position(grid: list[list[int]]) -> list[tuple[int, int]]:
    pos: list[tuple[int, int]] = []
    for y, row in enumerate(grid):
        for x, cell in enumerate(row):
            if cell != 15:
                pos.append((x, y))
    return pos
