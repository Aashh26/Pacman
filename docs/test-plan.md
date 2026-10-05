# Acceptance test plan

Manual tests, run before submission.

## Launch and configuration

| Test | Expected | Result |
|---|---|---|
| `python3 pac-man.py` | Usage message, exit code 1, no traceback | Pass |
| `python3 pac-man.py absent.json` | Clear error, exit code 1, no traceback | Pass |
| `python3 pac-man.py config.txt` | Rejected, the file must be JSON | Pass |
| Malformed JSON | Clear error, no traceback | Pass |
| `lives: -5` | Warning, default kept, game starts | Pass |
| Unknown key in the configuration | Ignored silently | Pass |
| Configuration file with `#` comment lines | Parsed correctly | Pass |
| `make run`, `make lint`, `make lint-strict`, `make clean` | All succeed | Pass |

## Display

| Test | Expected | Result |
|---|---|---|
| Maze drawn with a closed outer border | No gap, corners filled | Pass |
| Levels of different sizes | Tile size and offsets recomputed, maze stays centred | Pass |
| HUD always visible during play | Score, lives, level, time | Pass |
| Ghost states | Normal, edible, blinking near the end, eyes when eaten | Pass |
| Pac-Man orientation | Faces his direction of travel, mouth animated | Pass |

## Gameplay

| Test | Expected | Result |
|---|---|---|
| Pac-Man cannot cross a wall | Blocked | Pass |
| Turn requested before an intersection | Applied at the intersection, not through the wall | Pass |
| Eating a pacgum | Removed, score increased | Pass |
| Eating a super-pacgum | Ghosts become edible, they turn around | Pass |
| Eating an edible ghost | Becomes eyes, score increased | Pass |
| Eyes returning home | Shortest path, five second wait, then dangerous again | Pass |
| Touching a normal ghost | One life lost, entities replaced | Pass |
| Losing the last life | Game over screen with the final score | Pass |
| Clearing every pacgum | Next level, new maze, timer reset | Pass |
| Clearing every level | Victory screen | Pass |
| Timer reaching zero | One life lost, level timer reset | Pass |

## Screens

| Test | Expected | Result |
|---|---|---|
| Menu navigation with the arrows | Selection moves and wraps around | Pass |
| Instructions screen, Escape | Back to the menu | Pass |
| Highscores screen | Top 10, sorted | Pass |
| Pause | Game frozen, display still visible, P resumes, Escape returns to the menu | Pass |
| Name entry | Letters, digits and spaces only, 10 characters maximum, backspace works | Pass |
| Empty name | Validation refused | Pass |
| Score saved | Appears in the highscores, persisted to the file | Pass |

## Cheat mode

| Key | Expected | Result |
|---|---|---|
| C | Ghosts no longer take a life | Pass |
| F | Ghosts stop moving | Pass |
| N | Immediate jump to the next level | Pass |
| L | One extra life | Pass |
| S | Double speed, toggles back | Pass |

## Bugs found and fixed

| Bug | Cause | Fix |
|---|---|---|
| Pac-Man crossed walls on turns | Wall tested against `int(x)` while the entity sits between two cells | Decisions taken only when aligned on a cell |
| Pac-Man stopped one cell too early | Same cause | Same fix |
| Movement stuttered in long corridors | The same cell was snapped several frames in a row | The handled cell is remembered |
| Pac-Man escaped the maze | The cell was marked as handled before checking that the move was possible | The mark is written after the check |
| Ghosts froze against a wall | Same cause, in `Ghost.update` | Same fix |
| Edible ghosts oscillated between two cells | The half turn was allowed at every cell | The half turn is only forced once, when the ghost becomes edible |
| Eyes circled instead of going home | Greedy search stuck in a local minimum | Breadth-first search for the way home |
| Chasing ghosts could not get around walls | Same cause | Breadth-first search for Blinky and Pinky, greedy kept for the other two |
| Pacgums drawn in the wrong place and never disappearing | Stored as `(x, y)`, unpacked as `(row, col)` | Coordinate order unified across the project |
| Entities spawned inside the "42" pattern | Spawn cells computed without checking they were free | `nearest_free` searches outward for a corridor |
