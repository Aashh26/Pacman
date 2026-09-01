from enum import Enum, auto
from dataclasses import dataclass
from highscore import HighscoreTable
from progression import ScoreBoard
from config import GameConfig
from maze import Maze


class GameState(Enum):
    MAIN_MENU = auto()
    PLAYING = auto()
    PAUSED = auto()
    GAME_OVER = auto()
    VICTORY = auto()


@dataclass
class Game:
    state: GameState
    highscore: HighscoreTable
    config: GameConfig
    maze_actual: Maze
    
