from mazegenerator import MazeGenerator
from dataclasses import dataclass
from enum import Enum, auto


@dataclass
class Maze:
    player_spawn: tuple[int, int]
    ghost_spawns: list[tuple[int, int]]
    grid: list[list[int]]


class MazeGenerationError(Exception):
    pass


class Action(Enum):
    MOVE_UP = auto()
    MOVE_DOWN = auto()
    MOVE_LEFT = auto()
    MOVE_RIGHT = auto()


class GhostId(Enum):
    BLINKY = auto()
    PINKY = auto()
    INKY = auto()
    CLYDE = auto()


class GhostState(Enum):
    NORMAL = auto()
    EATEN = auto()
    EDIBLE = auto()
    EDIBLE_ENDING = auto()


@dataclass
class Ghost:
    identity: GhostId
    direction: Action
    x: float = 0
    y: float = 0
    state: GhostState = GhostState.NORMAL
    speed: float = 5.0

    def update(self, direction: Action, dt: float, grid: list[list[int]]) -> None:
        self.direction = direction
        current_x = int(self.x)
        current_y = int(self.y)
        distance = self.speed * dt
        if can_move(grid, current_x, current_y, self.direction):
            if self.direction == Action.MOVE_UP:
                self.y -= distance
            elif self.direction == Action.MOVE_DOWN:
                self.y += distance
            elif self.direction == Action.MOVE_LEFT:
                self.x -= distance
            elif self.direction == Action.MOVE_RIGHT:
                self.x += distance


@dataclass
class Player:
    x: float = 0
    y: float = 0
    speed: float = 5.0
    direction: Action = Action.MOVE_RIGHT

    def update(self, actions: list[Action], dt: float, grid: list[list[int]]) -> None:
        if len(actions) > 0:
            self.direction = actions[0]
        current_x = int(self.x)
        current_y = int(self.y)
        distance = self.speed * dt
        if can_move(grid, current_x, current_y, self.direction):
            if self.direction == Action.MOVE_UP:
                self.y -= distance
            elif self.direction == Action.MOVE_DOWN:
                self.y += distance
            elif self.direction == Action.MOVE_LEFT:
                self.x -= distance
            elif self.direction == Action.MOVE_RIGHT:
                self.x += distance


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


def get_pacgum_position(grid: list[list[int]]) -> set[tuple[int, int]]:
    pos: set[tuple[int, int]] = set()
    for y, row in enumerate(grid):
        for x, cell in enumerate(row):
            if cell != 15:
                pos.add((x, y))
    return pos


def delet_pacgum(pos: set[tuple[int, int]], joueur: tuple[int, int]) -> None:
    if joueur in pos:
        pos.remove(joueur)


def can_move(grid: list[list[int]], x: int, y: int, direction: Action) -> bool:
    """Permet de savoir si la direction demande est possible"""
    height = len(grid)
    width = len(grid[0])
    if x < 0 or y < 0:
        return False
    if x > (width - 1) or y > (height - 1):
        return False
    cell = grid[y][x]
    if direction == Action.MOVE_UP:
        return not cell & 1
    elif direction == Action.MOVE_DOWN:
        return not cell & 4
    elif direction == Action.MOVE_RIGHT:
        return not cell & 2
    elif direction == Action.MOVE_LEFT:
        return not cell & 8
