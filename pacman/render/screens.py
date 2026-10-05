import pygame
from maze import Action, GhostId, GhostState, Ghost, Player
from progression import ScoreBoard
from .layout import Geometry
from .assets import (
    WIDTH, HEIGHT, HUD_HEIGHT, MOUTH_PERIOD, BLINK_PERIOD,
    PACGUMS_COLOR, SUPER_PACGUMS_COLOR, FLOOR_COLOR,
    FONT_COLOR, OUTLINE, DIRECTION_FRAME, DEAD_FRAME,
)


def draw_text(
        text: str,
        font: pygame.font.Font,
        color: tuple[int, int, int],
        screen: pygame.Surface,
        **anchor: tuple[int, int]
        ) -> None:
    """Draw outlined text on the screen.

    Args:
        text: the string to display
        font: the font used to render it
        color: the fill color of the text
        screen: the window/canvas that we will draw on
        anchor: a single pygame.Rect position keyword (center, midleft, ...)
    """
    front = font.render(text, True, color)
    back = font.render(text, True, OUTLINE)
    rect = front.get_rect(**anchor)
    for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
        screen.blit(back, rect.move(dx, dy))
    screen.blit(front, rect)


def pick_wall_tile(
        row: int,
        col: int,
        rows: int,
        cols: int,
        tiles: dict[str, pygame.Surface]
        ) -> pygame.Surface:
    """Choose the wall tile for a cell, based on its position on the border.

    Args:
        row: row index of the cell
        col: column index of the cell
        rows: total number of rows in the grid
        cols: total number of columns in the grid
        tiles: the oriented wall tiles, keyed by position name

    Returns:
        the tile to blit on that cell
    """
    top = row == 0
    bottom = row == rows - 1
    left = col == 0
    right = col == cols - 1
    if top and left:
        return tiles["corner_tl"]
    if top and right:
        return tiles["corner_tr"]
    if bottom and left:
        return tiles["corner_bl"]
    if bottom and right:
        return tiles["corner_br"]
    if top:
        return tiles["top"]
    if bottom:
        return tiles["bottom"]
    if left:
        return tiles["left"]
    if right:
        return tiles["right"]
    return tiles["full"]


def draw_maze(
        grid: list[list[bool]],
        geometry: Geometry,
        screen: pygame.Surface,
        tiles: dict[str, pygame.Surface]
        ) -> None:
    """Draw the maze floor and walls on a given surface.

    Args:
        grid: if True its wall otherwise a corridor
        geometry: contains the conversion from grid to pixels
        screen: the window/canvas that we will draw on
        tiles: the oriented wall tiles, keyed by position name
    """
    cols = len(grid[0])
    rows = len(grid)
    screen.fill(FLOOR_COLOR, (
        geometry.offset_x,
        geometry.offset_y,
        cols * geometry.tile_size,
        rows * geometry.tile_size
    ))
    for row in range(rows):
        for col in range(cols):
            x_pixel = geometry.offset_x + col * geometry.tile_size
            y_pixel = geometry.offset_y + row * geometry.tile_size
            if grid[row][col]:
                screen.blit(
                    pick_wall_tile(row, col, rows, cols, tiles),
                    (x_pixel, y_pixel)
                )


def draw_pacgums(
        pacgums: set[tuple[int, int]],
        geometry: Geometry,
        screen: pygame.Surface
        ) -> None:
    """Draw the pacgums in the maze.

    Args:
        pacgums: position of the pacgums
        geometry: contains the conversion from grid to pixels
        screen: the window/canvas that we will draw on
    """
    for x, y in pacgums:
        x_pixel = geometry.offset_x + x * geometry.tile_size
        y_pixel = geometry.offset_y + y * geometry.tile_size
        center_x = x_pixel + geometry.tile_size // 2
        center_y = y_pixel + geometry.tile_size // 2
        pygame.draw.circle(
            surface=screen,
            center=(center_x, center_y),
            color=PACGUMS_COLOR,
            radius=max(geometry.tile_size // 8, 1)
        )


def draw_super_pacgums(
        pacgums: set[tuple[int, int]],
        geometry: Geometry,
        screen: pygame.Surface
        ) -> None:
    """Draw the super pacgums in the maze.

    Args:
        pacgums: position of the super pacgums
        geometry: contains the conversion from grid to pixels
        screen: the window/canvas that we will draw on
    """
    for x, y in pacgums:
        x_pixel = geometry.offset_x + x * geometry.tile_size
        y_pixel = geometry.offset_y + y * geometry.tile_size
        center_x = x_pixel + geometry.tile_size // 2
        center_y = y_pixel + geometry.tile_size // 2
        pygame.draw.circle(
            surface=screen,
            center=(center_x, center_y),
            color=SUPER_PACGUMS_COLOR,
            radius=max(geometry.tile_size // 3, 1)
        )


def draw_pacman(
        player: Player,
        geometry: Geometry,
        screen: pygame.Surface,
        open_frames: dict[Action, pygame.Surface],
        closed_frame: pygame.Surface
        ) -> None:
    """Draw pacman, alternating between open and closed mouth.

    Args:
        player: the player entity, drawn at its current position
        geometry: contains the conversion from grid to pixels
        screen: the window/canvas that we will draw on
        open_frames: the open-mouth sprite, one per direction
        closed_frame: the closed-mouth sprite, same for every direction
    """
    x_pixel = geometry.offset_x + player.x * geometry.tile_size
    y_pixel = geometry.offset_y + player.y * geometry.tile_size
    if pygame.time.get_ticks() % MOUTH_PERIOD < MOUTH_PERIOD // 2:
        sprite = open_frames[player.direction]
    else:
        sprite = closed_frame
    screen.blit(sprite, (round(x_pixel), round(y_pixel)))


def draw_ghosts(
        ghosts: list[Ghost],
        geometry: Geometry,
        screen: pygame.Surface,
        frames: dict[GhostId, list[pygame.Surface]],
        edible_frames: list[pygame.Surface],
        dead_frames: list[pygame.Surface]
        ) -> None:
    """Draw the ghosts in the maze, according to their state.

    Args:
        ghosts: all 4 ghosts
        geometry: contains the conversion from grid to pixels
        screen: the window/canvas that we will draw on
        frames: the direction frames of each ghost, keyed by identity
        edible_frames: the direction frames shared by edible ghosts
        dead_frames: the direction frames of the eyes going home
    """
    for ghost in ghosts:
        x_pixel = geometry.offset_x + ghost.x * geometry.tile_size
        y_pixel = geometry.offset_y + ghost.y * geometry.tile_size
        index = DIRECTION_FRAME[ghost.direction]
        if ghost.state == GhostState.EATEN:
            sprite = dead_frames[DEAD_FRAME[ghost.direction]]
        elif ghost.state == GhostState.EDIBLE:
            sprite = edible_frames[index]
        elif ghost.state == GhostState.EDIBLE_ENDING:
            if pygame.time.get_ticks() % BLINK_PERIOD < BLINK_PERIOD // 2:
                sprite = edible_frames[index]
            else:
                sprite = frames[ghost.identity][index]
        else:
            sprite = frames[ghost.identity][index]
        screen.blit(sprite, (round(x_pixel), round(y_pixel)))


def draw_hud(
        score_board: ScoreBoard,
        screen: pygame.Surface,
        font: pygame.font.Font
        ) -> None:
    """Draw the score, level, lives and remaining time.

    Args:
        score_board: holds the current score, level, lives and time
        screen: the window/canvas that we will draw on
        font: the font used for every HUD entry
    """
    middle = HUD_HEIGHT // 2
    draw_text(
        f"Level: {score_board.levels_index}",
        font, FONT_COLOR, screen,
        midleft=(40, middle)
    )
    draw_text(
        f"Score: {score_board.score_actual}",
        font, FONT_COLOR, screen,
        center=(WIDTH // 2, middle)
    )
    draw_text(
        f"Lives: {score_board.lives}",
        font, FONT_COLOR, screen,
        midright=(WIDTH - 40, middle)
    )
    draw_text(
        f"Time: {score_board.time:.0f}",
        font, FONT_COLOR, screen,
        bottomleft=(40, HEIGHT - 20)
    )


def draw_game_screen(
        grid: list[list[bool]],
        geometry: Geometry,
        screen: pygame.Surface,
        tiles: dict[str, pygame.Surface],
        pacgums: set[tuple[int, int]],
        super_pacgums: set[tuple[int, int]],
        player: Player,
        open_frames: dict[Action, pygame.Surface],
        closed_frame: pygame.Surface,
        ghosts: list[Ghost],
        ghost_frames: dict[GhostId, list[pygame.Surface]],
        edible_frames: list[pygame.Surface],
        dead_frames: list[pygame.Surface],
        score_board: ScoreBoard,
        font: pygame.font.Font
        ) -> None:
    """Draw the maze, the entities and the HUD.

    Args:
        grid: if True its wall otherwise a corridor
        geometry: contains the conversion from grid to pixels
        screen: the window/canvas that we will draw on
        tiles: the oriented wall tiles, keyed by position name
        pacgums: position of the pacgums
        super_pacgums: position of the super pacgums
        player: the player entity, drawn at its current position
        open_frames: the open-mouth sprite, one per direction
        closed_frame: the closed-mouth sprite
        ghosts: all 4 ghosts
        ghost_frames: the direction frames of each ghost, keyed by identity
        edible_frames: the direction frames shared by edible ghosts
        dead_frames: the direction frames of the eyes going home
        score_board: holds the current score, level, lives and time
        font: the font used for every HUD entry
    """
    draw_maze(grid, geometry, screen, tiles)
    draw_pacgums(pacgums, geometry, screen)
    draw_super_pacgums(super_pacgums, geometry, screen)
    draw_pacman(player, geometry, screen, open_frames, closed_frame)
    draw_ghosts(ghosts, geometry, screen, ghost_frames,
                edible_frames, dead_frames)
    draw_hud(score_board, screen, font)
