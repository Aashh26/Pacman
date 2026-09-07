from dataclasses import dataclass, field
from enum import Enum, auto
from maze import get_pacgum_position, Maze


class GameOutcome(Enum):
    IN_PROGRESS = auto()
    WON = auto()
    LOST = auto()


@dataclass
class ScoreBoard:
    score_actual: int = 0
    lives: int = 3
    levels_index: int = 0
    time: float = 90.0
    total_levels: int = 10
    pacgums_remaining: int = 0
    super_pacgums_remaining: set[tuple[int, int]] = field(default_factory=set)

    def add_pacgum(self, points: int) -> int:
        self.score_actual += points
        self.pacgums_remaining -= 1
        return self.score_actual

    def add_super_pacgum(self, points: int) -> int:
        self.score_actual += points
        return self.score_actual

    def add_ghost(self, points: int) -> int:
        self.score_actual += points
        return self.score_actual

    def lose_life(self) -> int:
        self.lives -= 1
        return self.lives

    def next_level(self, max_time: float, maze: Maze) -> None:
        self.super_pacgums_remaining = set(maze.ghost_spawns)
        self.levels_index += 1
        self.time = max_time
        self.pacgums_remaining = len(get_pacgum_position(maze.grid, maze.ghost_spawns))

    def tick(self, dt: float) -> None:
        self.time -= dt
        if self.time <= 0:
            self.lives = 0

    def outcome(self) -> GameOutcome:
        if self.lives <= 0:
            return GameOutcome.LOST
        elif self.levels_index >= self.total_levels:
            return GameOutcome.WON
        else:
            return GameOutcome.IN_PROGRESS
