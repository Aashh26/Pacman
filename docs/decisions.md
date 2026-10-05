# Technical decisions

## Four layers, with a written contract

Configuration, maze adapter, game logic, renderer. The contract between the logic and
the renderer was written before any code.

The decisive argument was testability: the logic must be testable without opening a
window, and the renderer must be buildable without the logic existing. That is what
allowed the display to be finished while the logic was still incomplete.

## Converted grid rather than bitmasks

The generator returns bitmasks, where a wall is an edge between two cells and has no
coordinates of its own. Pac-Man needs a wall to occupy a cell, so that it can be
drawn and so that it can block movement.

The conversion to `(2w+1) x (2h+1)` booleans is done once per level. The alternative,
decoding bits at every frame for every cell, would have had to happen twice — once in
the renderer and once in the collision code — and would have left two coordinate
systems in the project, which is a reliable source of off-by-one-cell bugs.

## `set` for the pacgums

The dominant operation is "is there a pacgum here", once per frame. A set answers in
constant time; a list of around two hundred entries would compare two hundred times
to conclude an absence.

The structure was chosen for the most frequent operation, not for the convenience of
the code that draws them.

## Enum rather than boolean for the ghost state

A boolean `is_edible` cannot express the end-of-effect blinking, nor the state of a
ghost that has been eaten. Four named states can.

## Decisions at cells, movement between them

Entities move continuously, in floats, so the motion does not depend on the frame
rate. The maze is discrete. Decisions are therefore only taken when an entity is
aligned on a cell, where its position is unambiguous.

## Greedy search for chasing, breadth-first search where it matters

Greedy distance minimisation reproduces the fallibility of the original arcade
ghosts: they get stuck behind walls, which is what makes them playable.

Breadth-first search is used in the two places where getting stuck is unacceptable:
the eyes returning home, and the two ghosts whose role is to corner the player.

## Lookup tables rather than branching

`KEY_TO_ACTION`, `DIRECTION_FRAME`, `STEP`, `SPRITE_ROTATION`. Each replaces a chain
of four conditions. Adding an entry is a line of data; adding a branch is a change to
the code that has to be re-read.
