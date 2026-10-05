# Timeline

Dates are the working days actually spent on the project. Adjust if your own record
differs.

## Planned

| Phase | Target | Content |
|---|---|---|
| 1 | Week 1 | Read the subject, split into layers, write the interface contract |
| 2 | Week 2 | Configuration, maze adapter, first entities, window and maze display |
| 3 | Week 3 | Game logic, ghost AI, screens, highscores |
| 4 | Week 4 | Packaging, documentation, polish |

## Actual

| Date | Done |
|---|---|
| Early Sept | Subject analysis. Four layers identified: configuration, maze adapter, logic, renderer. Interface contract written before any code. |
| Early Sept | Coordinate system derived on paper. `tile_size`, offsets, and the `t == 0` edge case found by calculation rather than by crashing. |
| Mid Sept | `bitmask_to_grid` written and validated in the terminal, then in a window. First maze on screen. |
| 17 Sept | Pacgums, Pac-Man, ghosts drawn. Keyboard input captured. flake8 and mypy strict configured and proven. |
| 23 Sept | Wall spritesheet integrated. Oriented border tiles. |
| 26 Sept | HUD: score, lives, level, remaining time. |
| 28 Sept | Screen state machine. Menu, instructions, pause, game over, victory, highscores, name entry. |
| 4 Oct | Ghost sprites and states. Animated Pac-Man. `window.py` split into `layout`, `assets`, `screens`, `window`. |
| 5 Oct | Game logic completed: `Game.update`, collisions, eating, level progression, ghost AI with BFS for the chasers and the eyes. Entry point, Makefile, cheat mode, documentation. |

## Gap between plan and reality

The renderer was ahead of schedule: it was developed against hand-made test data,
which decoupled it entirely from the state of the logic layer. That choice is what
allowed the display to be finished while the logic was still incomplete.

The logic layer was behind, and was finished in a single day at the end. The cost of
that compression is visible in the code: `draw_game_screen` carries fifteen
parameters where two grouping objects would do, and the last bugs were found by
playing rather than by testing. Both are documented as known limitations in the
README.

What worked: deriving the coordinate system and the bitmask conversion on paper
before writing code. Neither needed debugging afterwards.

What did not: starting the Itch.io build late instead of producing an empty build
early, as planned.
