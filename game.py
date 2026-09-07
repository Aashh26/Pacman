from enum import Enum, auto
from dataclasses import dataclass, field
from highscore import HighscoreTable
from progression import ScoreBoard
from config import GameConfig
from maze import Maze, Player, Ghost, generate_maze
from cheat import CheatState
import random


class GameState(Enum):
    MAIN_MENU = auto()
    PLAYING = auto()
    PAUSED = auto()
    GAME_OVER = auto()
    VICTORY = auto()


@dataclass
class Game:
    highscore: HighscoreTable
    config: GameConfig
    maze_actual: Maze
    player: Player
    score_board: ScoreBoard
    ghosts: list[Ghost]
    cheat_mode: CheatState = field(default_factory=CheatState)
    state: GameState = GameState.MAIN_MENU

    def skip_levels(self) -> None:
        if (self.score_board.levels_index + 1) >= len(self.config.levels):
            self.state = GameState.VICTORY
        else:
            seed = random.randint(1, 100000)
            niveau_suivant = self.config.levels[self.score_board.levels_index + 1]
            width = niveau_suivant["width"]
            height = niveau_suivant["height"]
            new_maze: Maze = generate_maze(width, height, seed)
            self.maze_actual = new_maze
            self.score_board.next_level(self.config.level_max_time, self.maze_actual)
