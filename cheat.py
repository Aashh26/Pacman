"""Cheat switches, meant to help the peer reviewer test the game."""
from dataclasses import dataclass


@dataclass
class CheatState:
    """Which cheats are currently active."""

    invincible: bool = False
    frozen_ghosts: bool = False
    speed_boost: bool = False
