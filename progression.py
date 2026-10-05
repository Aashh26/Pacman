"""Score, lives, level index and remaining time."""
from dataclasses import dataclass
from enum import Enum, auto


class GameOutcome(Enum):
    """How the current game is going."""

    IN_PROGRESS = auto()
    WON = auto()
    LOST = auto()


@dataclass
class ScoreBoard:
    """Everything the HUD shows and the game checks to end."""

    score_actual: int = 0
    lives: int = 3
    levels_index: int = 1
    time: float = 90.0
    total_levels: int = 10

    def add(self, points: int) -> None:
        """Add points to the score.

        Args:
            points: how many points were earned
        """
        self.score_actual += points

    def lose_life(self) -> int:
        """Remove one life.

        Returns:
            the number of lives left
        """
        self.lives -= 1
        return self.lives

    def tick(self, dt: float) -> bool:
        """Count down the level timer.

        Args:
            dt: seconds elapsed since the previous frame

        Returns:
            True when the time just ran out
        """
        self.time -= dt
        return self.time <= 0

    def outcome(self) -> GameOutcome:
        """Tell whether the game is over.

        Returns:
            the current outcome
        """
        if self.lives <= 0:
            return GameOutcome.LOST
        if self.levels_index > self.total_levels:
            return GameOutcome.WON
        return GameOutcome.IN_PROGRESS
