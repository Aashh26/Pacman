"""The game object: it owns the state and advances it every frame."""
import random
from dataclasses import dataclass, field
from enum import Enum, auto

from cheat import CheatState
from config import GameConfig
from highscore import HighscoreTable
from maze import (
    Action, Ghost, GhostId, GhostState, Maze, Player, build_level,
)
from progression import GameOutcome, ScoreBoard

EAT_DISTANCE = 0.5
EDIBLE_DURATION = 10.0


class GameState(Enum):
    """Which screen the application is showing."""

    MAIN_MENU = auto()
    PLAYING = auto()
    PAUSED = auto()
    GAME_OVER = auto()
    VICTORY = auto()
    HIGHSCORES = auto()
    ENTER_NAME = auto()
    INSTRUCTIONS = auto()


@dataclass
class Game:
    """Owns the level, the entities and the score, and advances them."""

    config: GameConfig
    highscore: HighscoreTable
    maze: Maze
    player: Player
    ghosts: list[Ghost]
    score: ScoreBoard
    cheat: CheatState = field(default_factory=CheatState)

    @classmethod
    def new(cls, config: GameConfig, highscore: HighscoreTable) -> "Game":
        """Build a fresh game on its first level.

        Args:
            config: the validated configuration
            highscore: the loaded highscore table

        Returns:
            a game ready to be played
        """
        level = config.levels[0]
        maze = build_level(level["width"], level["height"], config.seed)
        score = ScoreBoard(
            lives=config.lives,
            time=float(config.level_max_time),
            total_levels=len(config.levels),
        )
        game = cls(
            config=config,
            highscore=highscore,
            maze=maze,
            player=Player(),
            ghosts=[],
            score=score,
        )
        game.place_entities()
        return game

    def place_entities(self) -> None:
        """Put pacman and the ghosts back on their spawn cells."""
        self.player.respawn(self.maze.player_spawn)
        identities = [
            GhostId.BLINKY, GhostId.PINKY, GhostId.INKY, GhostId.CLYDE,
        ]
        self.ghosts = []
        for identity, spawn in zip(identities, self.maze.ghost_spawns):
            ghost = Ghost(identity=identity, home=spawn)
            ghost.respawn()
            self.ghosts.append(ghost)

    def next_level(self) -> None:
        """Move on to the next level, or end the game when there is none."""
        self.score.levels_index += 1
        if self.score.levels_index > self.score.total_levels:
            return
        level = self.config.levels[self.score.levels_index - 1]
        seed = random.randint(1, 100000)
        self.maze = build_level(level["width"], level["height"], seed)
        self.score.time = float(self.config.level_max_time)
        self.place_entities()

    def eat(self) -> None:
        """Collect whatever pacman is standing on."""
        cell = (round(self.player.x), round(self.player.y))
        if cell in self.maze.pacgums:
            self.maze.pacgums.discard(cell)
            self.score.add(self.config.point_per_pacgum)
        elif cell in self.maze.super_pacgums:
            self.maze.super_pacgums.discard(cell)
            self.score.add(self.config.point_per_super_pacgum)
            for ghost in self.ghosts:
                if ghost.state != GhostState.EATEN:
                    ghost.state = GhostState.EDIBLE
                    ghost.timer = EDIBLE_DURATION

    def collide(self) -> None:
        """Resolve every contact between pacman and a ghost."""
        for ghost in self.ghosts:
            if ghost.state == GhostState.EATEN:
                continue
            close = (abs(ghost.x - self.player.x) < EAT_DISTANCE
                     and abs(ghost.y - self.player.y) < EAT_DISTANCE)
            if not close:
                continue
            if ghost.state in (GhostState.EDIBLE, GhostState.EDIBLE_ENDING):
                ghost.state = GhostState.EATEN
                self.score.add(self.config.point_per_ghost)
            elif not self.cheat.invincible:
                self.lose_life()
                return

    def lose_life(self) -> None:
        """Take one life away and restart the level layout."""
        self.score.lose_life()
        if self.score.lives > 0:
            self.place_entities()

    def update(self, dt: float, actions: list[Action]) -> None:
        """Advance the whole game by one frame.

        Args:
            dt: seconds elapsed since the previous frame
            actions: the directions asked by the player this frame
        """
        self.player.update(actions, dt, self.maze.grid)
        if not self.cheat.frozen_ghosts:
            for ghost in self.ghosts:
                ghost.update(dt, self.maze.grid, self.player)
        self.eat()
        self.collide()
        if self.score.tick(dt):
            self.lose_life()
            self.score.time = float(self.config.level_max_time)
        if not self.maze.pacgums and not self.maze.super_pacgums:
            self.next_level()

    def outcome(self) -> GameOutcome:
        """Tell whether the game is over.

        Returns:
            the current outcome
        """
        return self.score.outcome()
