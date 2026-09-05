from dataclasses import dataclass


@dataclass
class CheatState:
    invincible: bool = False
    freeze_ghost: bool = False
    speed_boost: bool = False
