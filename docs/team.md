# Team organization

## Division of work

The project was split by layer rather than by feature, so that each side could work
behind a written interface instead of waiting on the other.

| Area | Owner |
|---|---|
| Configuration parsing and validation (`config.py`) | Partner |
| Highscore storage (`highscore.py`) | Partner |
| Score, lives, level and timer (`progression.py`) | Partner |
| First versions of the entities and movement rules (`maze.py`) | Partner |
| `Game` skeleton and screen states (`game.py`) | Partner |
| Makefile and dependency setup | Partner |
| Ghost and wall sprites | Partner |
| Bitmask to grid conversion (`maze_adapter.py`) | ounouma |
| Coordinate system and geometry (`layout.py`) | ounouma |
| Asset loading and lookup tables (`assets.py`) | ounouma |
| Every drawing function (`screens.py`) | ounouma |
| Game loop and screen state machine (`window.py`) | ounouma |
| Highscore screens and name entry | ounouma |
| Ghost AI (`next_direction`, `target_cell`, `first_step_to`) | ounouma |
| Level construction on the converted grid (`build_level`) | ounouma |
| `Game.update`, collisions, eating, level progression | ounouma |
| Entry point, cheat mode, documentation | ounouma |

## How decisions were made

Interface decisions were taken together and written down before being implemented.
The three seams between the two halves were fixed early:

1. the state the logic exposes and the renderer reads
2. `next_direction(ghost, player, grid)`, the only function crossing the line in the
   other direction
3. the configuration object

Everything else was local to one side and decided by its owner.

Two conventions were adopted from the partner's existing code rather than imposed:
`(x, y)` as the coordinate order, and floating-point entity positions for continuous
movement. Aligning on what already existed was cheaper than converting it.

## How issues were handled

The main technical issue was a representation mismatch found mid-project: the logic
was written against the raw bitmask grid from the generator, while the renderer
worked on the converted grid where a wall occupies a cell. The two are not offset
versions of each other, they are incompatible — a position in one means nothing in
the other.

It was raised in writing with a concrete example (a `15 x 15` configuration produces
a `31 x 31` playfield, so the centre is at `(15, 15)` and not at `(7, 7)`), and
resolved by porting the logic onto the converted grid. `can_move` became simpler in
the process: it reads a boolean instead of decoding bits.

A second issue, the movement of entities through walls on turns, was traced to
testing walls against `int(x)` while the entity sits between two cells. It was fixed
by only taking decisions when an entity is aligned on a cell.
