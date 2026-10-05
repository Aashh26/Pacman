import pygame
from maze import Action, GhostId
import os
import sys

WIDTH = 1600
HEIGHT = 900
HUD_HEIGHT = 80
MOUTH_PERIOD = 300
BLINK_PERIOD = 250
SPRITE_SIZE = 16

PACGUMS_COLOR = (255, 255, 150)
SUPER_PACGUMS_COLOR = (255, 153, 28)
PACMAN_COLOR = (255, 237, 41)
FLOOR_COLOR = (0, 0, 0)
FONT_COLOR = (21, 235, 210)
OUTLINE = (255, 255, 255)


def resource_path(relative: str) -> str:
    """Give the real path of a bundled resource.

    Args:
        relative: path relative to the project root

    Returns:
        the absolute path, inside the bundle when frozen
    """
    base = getattr(sys, "_MEIPASS", None)
    if base is None:
        return os.path.join(os.path.abspath("."), relative)
    return os.path.join(base, relative.replace("pacman/assets", "game_assets"))


FONT_PATH = resource_path("pacman/assets/bubble.ttf")
FONT_SIZE = 50

KEY_TO_ACTION = {
    pygame.K_UP: Action.MOVE_UP,
    pygame.K_DOWN: Action.MOVE_DOWN,
    pygame.K_RIGHT: Action.MOVE_RIGHT,
    pygame.K_LEFT: Action.MOVE_LEFT,
}
DIRECTION_FRAME = {
    Action.MOVE_RIGHT: 0,
    Action.MOVE_UP: 1,
    Action.MOVE_LEFT: 2,
    Action.MOVE_DOWN: 3,
}
DEAD_FRAME = {
    Action.MOVE_RIGHT: 0,
    Action.MOVE_LEFT: 1,
    Action.MOVE_UP: 2,
    Action.MOVE_DOWN: 3,
}
SPRITE_ROTATION = {
    Action.MOVE_RIGHT: 0,
    Action.MOVE_UP: 90,
    Action.MOVE_LEFT: 180,
    Action.MOVE_DOWN: 270,
}
GHOST_SHEETS = {
    GhostId.BLINKY: resource_path("pacman/assets/Sprite-Blinky.png"),
    GhostId.PINKY: resource_path("pacman/assets/Sprite-Pinky.png"),
    GhostId.INKY: resource_path("pacman/assets/Sprite-Inky.png"),
    GhostId.CLYDE: resource_path("pacman/assets/Sprite-Clyde.png"),
}
MENU_ENTRIES = ["Jouer", "Highscores", "Instructions", "Quitter"]
INSTRUCTIONS_LINES = [
    "Fleches : deplacer Pac-Man",
    "P : pause / reprendre",
    "ECHAP : retour au menu",
    "",
    "Mange tous les pacgums pour finir le niveau.",
    "Les super-pacgums rendent les fantomes comestibles.",
    "Tu perds une vie si un fantome te touche.",
    "",
    "Triche (pour la correction) :",
    "C invincible   F fige les fantomes",
    "N niveau suivant   L vie en plus   S vitesse x2",
]


def cut_sheet(
        path: str,
        count: int,
        size: int,
        alpha: bool = True
        ) -> list[pygame.Surface]:
    """Cut a horizontal spritesheet into scaled frames.

    Args:
        path: path to the spritesheet image
        count: number of frames in the sheet
        size: width and height of each frame once scaled
        alpha: True to keep per-pixel transparency

    Returns:
        the frames, in the order they appear in the sheet
    """
    if alpha:
        sheet = pygame.image.load(path).convert_alpha()
    else:
        sheet = pygame.image.load(path).convert()
    return [
        pygame.transform.scale(
            sheet.subsurface((i * SPRITE_SIZE, 0, SPRITE_SIZE, SPRITE_SIZE)),
            (size, size)
        )
        for i in range(count)
    ]
