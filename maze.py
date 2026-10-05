"""Maze generation, entities and movement rules."""
from dataclasses import dataclass
from enum import Enum, auto
from collections import deque
from mazegenerator import MazeGenerator

from pacman.render.maze_adapter import bitmask_to_grid


class MazeGenerationError(Exception):
    """Raised when the external maze generator fails."""


class Action(Enum):
    """A movement direction."""

    MOVE_UP = auto()
    MOVE_DOWN = auto()
    MOVE_LEFT = auto()
    MOVE_RIGHT = auto()


class GhostId(Enum):
    """Identity of one of the four ghosts."""

    BLINKY = auto()
    PINKY = auto()
    INKY = auto()
    CLYDE = auto()


class GhostState(Enum):
    """What a ghost is currently doing."""

    NORMAL = auto()
    EATEN = auto()
    EDIBLE = auto()
    EDIBLE_ENDING = auto()


STEP = {
    Action.MOVE_UP: (0, -1),
    Action.MOVE_DOWN: (0, 1),
    Action.MOVE_LEFT: (-1, 0),
    Action.MOVE_RIGHT: (1, 0),
}
OPPOSITE = {
    Action.MOVE_UP: Action.MOVE_DOWN,
    Action.MOVE_DOWN: Action.MOVE_UP,
    Action.MOVE_LEFT: Action.MOVE_RIGHT,
    Action.MOVE_RIGHT: Action.MOVE_LEFT,
}


@dataclass
class Maze:
    """A playable level: walls, spawns and collectibles."""

    grid: list[list[bool]]
    player_spawn: tuple[int, int]
    ghost_spawns: list[tuple[int, int]]
    pacgums: set[tuple[int, int]]
    super_pacgums: set[tuple[int, int]]


def can_move(
        grid: list[list[bool]],
        x: int,
        y: int,
        direction: Action
        ) -> bool:
    """Tell whether the neighbour cell in that direction is free.

    Args:
        grid: if True its wall otherwise a corridor
        x: column of the current cell
        y: row of the current cell
        direction: the move to test

    Returns:
        True when the entity can step there
    """
    rows = len(grid)
    cols = len(grid[0])
    if x <= 0 or y <= 0 or x >= cols - 1 or y >= rows - 1:
        return False
    dx, dy = STEP[direction]
    return not grid[y + dy][x + dx]


def nearest_free(
        grid: list[list[bool]],
        x: int,
        y: int
        ) -> tuple[int, int]:
    """Find the closest corridor cell around a position.

    Args:
        grid: if True its wall otherwise a corridor
        x: wanted column
        y: wanted row

    Returns:
        the coordinates of a free cell
    """
    rows = len(grid)
    cols = len(grid[0])
    for radius in range(max(rows, cols)):
        for dy in range(-radius, radius + 1):
            for dx in range(-radius, radius + 1):
                nx = x + dx
                ny = y + dy
                if 0 < nx < cols - 1 and 0 < ny < rows - 1:
                    if not grid[ny][nx]:
                        return (nx, ny)
    return (1, 1)


def build_level(width: int, height: int, seed: int) -> Maze:
    """Generate a level and place every element on the converted grid.

    Args:
        width: maze width in cells, as given by the config
        height: maze height in cells, as given by the config
        seed: seed handed to the external generator

    Returns:
        the playable level
    """
    try:
        generator = MazeGenerator(size=(width, height), perfect=False)
        generator.generate(seed=seed)
        grid = bitmask_to_grid(generator.maze)
    except Exception as error:
        raise MazeGenerationError("maze generation failed") from error
    rows = len(grid)
    cols = len(grid[0])
    player_spawn = nearest_free(grid, 2 * (width // 2) + 1,
                                2 * (height // 2) + 1)
    corners = [
        (1, 1),
        (cols - 2, 1),
        (1, rows - 2),
        (cols - 2, rows - 2),
    ]
    ghost_spawns = [nearest_free(grid, x, y) for x, y in corners]
    super_pacgums = set(ghost_spawns)
    pacgums = {
        (x, y)
        for y in range(rows)
        for x in range(cols)
        if not grid[y][x]
    }
    pacgums -= super_pacgums
    pacgums.discard(player_spawn)
    return Maze(grid, player_spawn, ghost_spawns, pacgums, super_pacgums)


def legal_moves(
        grid: list[list[bool]],
        x: int,
        y: int,
        current: Action
        ) -> list[Action]:
    """List the moves available from a cell, avoiding a half turn.

    Args:
        grid: if True its wall otherwise a corridor
        x: column of the cell
        y: row of the cell
        current: direction the entity is already following

    Returns:
        the playable directions, never empty unless fully walled in
    """
    options = [
        move for move in Action
        if can_move(grid, x, y, move)
    ]
    forward = [move for move in options if move != OPPOSITE[current]]
    return forward if forward else options


def target_cell(ghost: "Ghost", player: "Player") -> tuple[int, int]:
    """Give the cell a ghost is currently aiming at.

    Args:
        ghost: the ghost taking a decision
        player: the player it chases or flees

    Returns:
        the coordinates the ghost wants to reach
    """
    px = round(player.x)
    py = round(player.y)
    if ghost.identity == GhostId.INKY:
        dx, dy = STEP[player.direction]
        return (px + dx * 2 - 4, py + dy * 2 - 4)
    if ghost.state in (GhostState.EDIBLE, GhostState.EDIBLE_ENDING):
        return (px, py)
    if ghost.state == GhostState.EATEN:
        return ghost.home
    if ghost.identity == GhostId.PINKY:
        dx, dy = STEP[player.direction]
        return (px + dx * 4, py + dy * 4)
    if ghost.identity == GhostId.CLYDE:
        far = abs(px - ghost.x) + abs(py - ghost.y) > 8
        return (px, py) if far else ghost.home
    return (px, py)


def first_step_to(
        grid: list[list[bool]],
        start: tuple[int, int],
        goal: tuple[int, int]
        ) -> Action | None:
    """Give the first move of a shortest path between two cells.

    Args:
        grid: if True its wall otherwise a corridor
        start: the cell to leave
        goal: the cell to reach

    Returns:
        the direction to take, or None when there is no path
    """
    if start == goal:
        return None
    came: dict[tuple[int, int], tuple[tuple[int, int], Action]] = {}
    seen = {start}
    queue = deque([start])
    while queue:
        cell = queue.popleft()
        for move in Action:
            if not can_move(grid, cell[0], cell[1], move):
                continue
            dx, dy = STEP[move]
            nxt = (cell[0] + dx, cell[1] + dy)
            if nxt in seen:
                continue
            seen.add(nxt)
            came[nxt] = (cell, move)
            if nxt == goal:
                node = nxt
                while came[node][0] != start:
                    node = came[node][0]
                return came[node][1]
            queue.append(nxt)
    return None


def next_direction(
        ghost: "Ghost",
        player: "Player",
        grid: list[list[bool]]
        ) -> Action:
    """Choose where a ghost goes from its current cell.

    Args:
        ghost: the ghost taking a decision
        player: the player it chases or flees
        grid: if True its wall otherwise a corridor

    Returns:
        a direction that never walks into a wall
    """
    x = round(ghost.x)
    y = round(ghost.y)
    if ghost.state == GhostState.EATEN:
        move = first_step_to(grid, (x, y), ghost.home)
        if move is not None:
            return move
    elif ghost.identity in (GhostId.BLINKY, GhostId.PINKY):
        tx, ty = target_cell(ghost, player)
        move = first_step_to(grid, (x, y), (tx, ty))
        if move is not None:
            return move
    options = legal_moves(grid, x, y, ghost.direction)
    if not options:
        return ghost.direction
    fleeing = ghost.state in (GhostState.EDIBLE, GhostState.EDIBLE_ENDING)
    tx, ty = target_cell(ghost, player)

    def score(move: Action) -> int:
        dx, dy = STEP[move]
        return abs(x + dx - tx) + abs(y + dy - ty)

    return max(options, key=score) if fleeing else min(options, key=score)


@dataclass
class Player:
    """Pac-Man, moving cell by cell through the corridors."""

    x: float = 0.0
    y: float = 0.0
    speed: float = 5.0
    direction: Action = Action.MOVE_RIGHT
    wanted: Action = Action.MOVE_RIGHT
    last_cell: tuple[int, int] = (-1, -1)

    def respawn(self, spawn: tuple[int, int]) -> None:
        """Put the player back on its starting cell.

        Args:
            spawn: the cell to return to
        """
        self.x = float(spawn[0])
        self.y = float(spawn[1])
        self.direction = Action.MOVE_RIGHT
        self.wanted = Action.MOVE_RIGHT
        self.last_cell = (-1, -1)

    def update(
            self,
            actions: list[Action],
            dt: float,
            grid: list[list[bool]]
            ) -> None:
        """Apply the wanted direction when aligned, then move.

        Args:
            actions: the directions asked by the player this frame
            dt: seconds elapsed since the previous frame
            grid: if True its wall otherwise a corridor
        """
        if actions:
            self.wanted = actions[0]
        distance = self.speed * dt
        cell = (round(self.x), round(self.y))
        aligned = (abs(self.x - cell[0]) <= distance
                   and abs(self.y - cell[1]) <= distance)
        if aligned and cell != self.last_cell:
            self.x = float(cell[0])
            self.y = float(cell[1])
            if can_move(grid, cell[0], cell[1], self.wanted):
                self.direction = self.wanted
            if not can_move(grid, cell[0], cell[1], self.direction):
                return
            self.last_cell = cell
        dx, dy = STEP[self.direction]
        self.x += dx * distance
        self.y += dy * distance


@dataclass
class Ghost:
    """One of the four ghosts, driven by its own decision function."""

    identity: GhostId
    direction: Action = Action.MOVE_UP
    home: tuple[int, int] = (1, 1)
    x: float = 0.0
    y: float = 0.0
    state: GhostState = GhostState.NORMAL
    timer: float = 0.0
    speed: float = 4.0
    last_cell: tuple[int, int] = (-1, -1)
    respawn_timer: float = 0.0

    def respawn(self) -> None:
        """Send the ghost back to its corner, alive and dangerous."""
        self.x = float(self.home[0])
        self.y = float(self.home[1])
        self.state = GhostState.NORMAL
        self.timer = 0.0
        self.last_cell = (-1, -1)

    def update(
            self,
            dt: float,
            grid: list[list[bool]],
            player: Player
            ) -> None:
        """Count down the edible timer, choose a direction, then move.

        Args:
            dt: seconds elapsed since the previous frame
            grid: if True its wall otherwise a corridor
            player: the player, used as a target
        """
        if self.respawn_timer > 0:
            self.respawn_timer -= dt
            if self.respawn_timer <= 0:
                self.state = GhostState.NORMAL
            return
        if self.state in (GhostState.EDIBLE, GhostState.EDIBLE_ENDING):
            self.timer -= dt
            if self.timer <= 0:
                self.state = GhostState.NORMAL
            elif self.timer <= 4.0:
                self.state = GhostState.EDIBLE_ENDING
        speed = self.speed * 2 if self.state == GhostState.EATEN\
            else self.speed
        distance = speed * dt
        cell = (round(self.x), round(self.y))
        aligned = (abs(self.x - cell[0]) <= distance
                   and abs(self.y - cell[1]) <= distance)
        if aligned and cell != self.last_cell:
            self.x = float(cell[0])
            self.y = float(cell[1])
            self.last_cell = cell
            if self.state == GhostState.EATEN and cell == self.home:
                self.respawn_timer = 3.0
            self.direction = next_direction(self, player, grid)
        dx, dy = STEP[self.direction]
        self.x += dx * distance
        self.y += dy * distance
