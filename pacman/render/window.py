"""Pac-Man window: owns the game loop and the screen states."""
import pygame
from config import load_config
from game import Game, GameState
from highscore import HighscoreTable
from maze import Action, GhostId
from progression import GameOutcome
from .assets import (
    GHOST_SHEETS, HEIGHT, HUD_HEIGHT, FONT_COLOR, FONT_PATH, FONT_SIZE,
    INSTRUCTIONS_LINES, KEY_TO_ACTION, MENU_ENTRIES, PACMAN_COLOR,
    SPRITE_ROTATION, WIDTH, cut_sheet, resource_path,
)
from .layout import Geometry
from .screens import draw_game_screen, draw_text


def load_tiles(tile_size: int) -> tuple[
        dict[str, pygame.Surface],
        dict[Action, pygame.Surface],
        pygame.Surface,
        dict[GhostId, list[pygame.Surface]],
        list[pygame.Surface],
        list[pygame.Surface]]:
    """Load and scale every sprite for a given tile size.

    Args:
        tile_size: side of a cell in pixels

    Returns:
        the wall tiles, the open and closed pacman sprites, the ghost
        frames, the edible frames and the dead frames
    """
    walls = cut_sheet(resource_path("pacman/assets/river.png"), 7,
                      tile_size, False)
    tiles = {
        "full": walls[4],
        "top": walls[0],
        "bottom": pygame.transform.rotate(walls[0], 180),
        "right": walls[3],
        "left": pygame.transform.rotate(walls[3], 180),
        "corner_tl": walls[5],
        "corner_tr": pygame.transform.rotate(walls[5], -90),
        "corner_br": pygame.transform.rotate(walls[5], 180),
        "corner_bl": pygame.transform.rotate(walls[5], 90),
    }
    pac = cut_sheet(resource_path("pacman/assets/pacman.png"), 2, tile_size)
    opened = {
        direction: pygame.transform.rotate(pac[0], angle)
        for direction, angle in SPRITE_ROTATION.items()
    }
    ghosts_frames = {
        identity: cut_sheet(resource_path(path), 4, tile_size)
        for identity, path in GHOST_SHEETS.items()
    }
    edible = cut_sheet(resource_path("pacman/assets/edible.png"), 4, tile_size)
    dead = cut_sheet(resource_path("pacman/assets/dead.png"), 4, tile_size)
    return tiles, opened, pac[1], ghosts_frames, edible, dead


def run(config_path: str) -> None:
    """Open the window and run the game loop until the player quits.

    Args:
        config_path: path to the JSON configuration file
    """
    pygame.init()
    font = pygame.font.Font(FONT_PATH, FONT_SIZE)

    running = True
    state = GameState.MAIN_MENU
    clock = pygame.time.Clock()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Pac-Man")

    config = load_config(config_path)
    table = HighscoreTable(config.highscore_filename)
    table.load()
    game = Game.new(config, table)

    geometry = Geometry.from_window(game.maze.grid, WIDTH, HEIGHT, HUD_HEIGHT)
    grid_size = (len(game.maze.grid), len(game.maze.grid[0]))
    (wall_tiles, pacman_open, pacman_closed,
     ghost_frames, edible_frames, dead_frames) = load_tiles(geometry.tile_size)

    veil = pygame.Surface((WIDTH, HEIGHT))
    veil.fill((0, 0, 0))
    veil.set_alpha(150)

    menu_index = 0
    typed_name = ""

    while running:
        screen.fill(color=(0, 0, 0))
        action: list[Action] = []
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                if state == GameState.MAIN_MENU:
                    if event.key == pygame.K_UP:
                        menu_index = (menu_index - 1) % len(MENU_ENTRIES)
                    elif event.key == pygame.K_DOWN:
                        menu_index = (menu_index + 1) % len(MENU_ENTRIES)
                    elif event.key == pygame.K_RETURN:
                        if menu_index == 0:
                            game = Game.new(config, table)
                            state = GameState.PLAYING
                        elif menu_index == 1:
                            state = GameState.HIGHSCORES
                        elif menu_index == 2:
                            state = GameState.INSTRUCTIONS
                        else:
                            running = False
                    elif event.key == pygame.K_ESCAPE:
                        running = False
                elif state == GameState.INSTRUCTIONS:
                    if event.key == pygame.K_ESCAPE:
                        state = GameState.MAIN_MENU
                elif state == GameState.HIGHSCORES:
                    if event.key == pygame.K_ESCAPE:
                        state = GameState.MAIN_MENU
                elif state in (GameState.GAME_OVER, GameState.VICTORY):
                    if event.key == pygame.K_RETURN:
                        state = GameState.ENTER_NAME
                elif state == GameState.ENTER_NAME:
                    if event.key == pygame.K_BACKSPACE:
                        typed_name = typed_name[:-1]
                    elif event.key == pygame.K_RETURN:
                        if typed_name.strip():
                            table.add_score(typed_name,
                                            game.score.score_actual)
                            table.save()
                            typed_name = ""
                            state = GameState.MAIN_MENU
                    elif len(typed_name) < 10 and (
                            event.unicode.isalnum()
                            or event.unicode.isspace()):
                        typed_name += event.unicode
                elif state == GameState.PLAYING:
                    if event.key == pygame.K_ESCAPE:
                        state = GameState.MAIN_MENU
                    elif event.key == pygame.K_p:
                        state = GameState.PAUSED
                    elif event.key == pygame.K_c:
                        game.cheat.invincible = not game.cheat.invincible
                    elif event.key == pygame.K_f:
                        game.cheat.frozen_ghosts = (
                            not game.cheat.frozen_ghosts)
                    elif event.key == pygame.K_n:
                        game.next_level()
                    elif event.key == pygame.K_l:
                        game.score.lives += 1
                    elif event.key == pygame.K_s:
                        if game.player.speed < 9.0:
                            game.player.speed = 9.0
                        else:
                            game.player.speed = 5.0
                    else:
                        value = KEY_TO_ACTION.get(event.key)
                        if value is not None:
                            action.append(value)
                elif state == GameState.PAUSED:
                    if event.key == pygame.K_p:
                        state = GameState.PLAYING
                    elif event.key == pygame.K_ESCAPE:
                        state = GameState.MAIN_MENU

        dt = clock.tick(60)
        if state == GameState.PLAYING:
            game.update(dt / 1000, action)
            new_size = (len(game.maze.grid), len(game.maze.grid[0]))
            if new_size != grid_size:
                grid_size = new_size
                geometry = Geometry.from_window(
                    game.maze.grid, WIDTH, HEIGHT, HUD_HEIGHT)
                (wall_tiles, pacman_open, pacman_closed,
                 ghost_frames, edible_frames, dead_frames) = load_tiles(
                    geometry.tile_size)
            outcome = game.outcome()
            if outcome == GameOutcome.LOST:
                state = GameState.GAME_OVER
            elif outcome == GameOutcome.WON:
                state = GameState.VICTORY

        if state == GameState.MAIN_MENU:
            draw_text("PAC-MAN", font, FONT_COLOR, screen,
                      center=(WIDTH // 2, 120))
            for i, entry in enumerate(MENU_ENTRIES):
                color = PACMAN_COLOR if i == menu_index else FONT_COLOR
                draw_text(entry, font, color, screen,
                          center=(WIDTH // 2, 350 + i * 70))
        elif state == GameState.INSTRUCTIONS:
            draw_text("INSTRUCTIONS", font, FONT_COLOR, screen,
                      center=(WIDTH // 2, 80))
            for i, line in enumerate(INSTRUCTIONS_LINES):
                draw_text(line, font, FONT_COLOR, screen,
                          center=(WIDTH // 2, 200 + i * 50))
        elif state == GameState.HIGHSCORES:
            draw_text("HIGHSCORE", font, FONT_COLOR, screen,
                      center=(WIDTH // 2, 50))
            for i, score_entry in enumerate(table.entries):
                draw_text(f"{score_entry.name} : {score_entry.score}",
                          font, FONT_COLOR, screen,
                          center=(WIDTH // 2, 200 + i * 60))
        elif state == GameState.ENTER_NAME:
            draw_text("ENTER YOUR NAME", font, FONT_COLOR, screen,
                      center=(WIDTH // 2, HEIGHT // 2 - 60))
            draw_text(typed_name, font, FONT_COLOR, screen,
                      center=(WIDTH // 2, HEIGHT // 2 + 20))
        else:
            draw_game_screen(game.maze.grid, geometry, screen, wall_tiles,
                             game.maze.pacgums, game.maze.super_pacgums,
                             game.player, pacman_open, pacman_closed,
                             game.ghosts, ghost_frames, edible_frames,
                             dead_frames, game.score, font)
            if state == GameState.PAUSED:
                screen.blit(veil, (0, 0))
                draw_text("PAUSE", font, FONT_COLOR, screen,
                          center=(WIDTH // 2, HEIGHT // 2 - 60))
                draw_text("[P] Reprendre", font, FONT_COLOR, screen,
                          center=(WIDTH // 2, HEIGHT // 2 + 20))
                draw_text("[ECHAP] Menu principal", font, FONT_COLOR, screen,
                          center=(WIDTH // 2, HEIGHT // 2 + 80))
            elif state == GameState.GAME_OVER:
                screen.blit(veil, (0, 0))
                draw_text("GAME OVER", font, FONT_COLOR, screen,
                          center=(WIDTH // 2, HEIGHT // 2))
                draw_text(f"Score final : {game.score.score_actual}",
                          font, FONT_COLOR, screen,
                          center=(WIDTH // 2, HEIGHT // 2 + 80))
            elif state == GameState.VICTORY:
                screen.blit(veil, (0, 0))
                draw_text("VICTORY", font, FONT_COLOR, screen,
                          center=(WIDTH // 2, HEIGHT // 2 - 80))
                draw_text("Bravo, tu as fini tous les niveaux !",
                          font, FONT_COLOR, screen,
                          center=(WIDTH // 2, HEIGHT // 2))
                draw_text(f"Score final : {game.score.score_actual}",
                          font, FONT_COLOR, screen,
                          center=(WIDTH // 2, HEIGHT // 2 + 80))

        pygame.display.flip()

    pygame.quit()
