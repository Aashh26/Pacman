# Risk analysis

| Risk | Likelihood | Impact | Mitigation | Outcome |
|---|---|---|---|---|
| The two halves do not fit together at integration | High | Critical | Written interface contract before any code; renderer developed against hand-made test data | Occurred, in the form of the bitmask / converted-grid mismatch. Contained because the renderer did not depend on the logic to run. |
| One side falls behind and blocks the other | Medium | Critical | Each layer buildable and testable in isolation | Occurred. The renderer kept progressing; the logic layer was completed at the end. |
| The external A-Maze-ing package behaves differently than documented | Medium | High | Adapter layer isolating the package behind one function; output inspected on a small maze before any code | No impact. The adapter absorbed the bitmask format entirely. |
| A configuration value crashes the game during the defense | High | Critical | Per-key validation with clamping; broad handler at the entry point; the subject states the configuration will be changed during the review | Mitigated. No input produces a traceback. |
| Ghosts get stuck or behave absurdly | Medium | Medium | Greedy search for chasing, breadth-first search where getting stuck is unacceptable (eyes returning home) | Occurred during development, fixed. |
| Levels of unexpected size break the display | Medium | Medium | Tile size derived from the final grid dimensions, recomputed when they change | No impact. |
| Packaging fails at the last minute | High | High | Plan an empty build early | Not mitigated. The build was left to the end, which is the main process failure of this project. |
| Assets missing or in the wrong format | Medium | Low | Spritesheets cut by a single function, sprite size centralised | Minor impact: one sheet used a different direction order, handled with a second lookup table. |
