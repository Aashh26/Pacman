from dataclasses import dataclass
from typing import Self


@dataclass(frozen=True)
class Geometry:
    """Store conversion formulas from grid to pixels."""

    tile_size: int
    offset_x: int
    offset_y: int

    @classmethod
    def from_window(
        cls,
        grid: list[list[bool]],
        width: int,
        height: int,
        hud_height: int
    ) -> Self:
        """Build a Geometry from the window size and the maze grid.

        Args:
            grid: if True its wall otherwise a corridor
            width: width of the window
            height: height of the window
            hud_height: space reserved for the HUD at the top of the window

        Returns:
            the geometry used to convert grid cells into pixels
        """
        cols = len(grid[0])
        rows = len(grid)
        tile_size = min(width // cols, (height - hud_height) // rows)
        offset_x = (width - tile_size * cols) // 2
        offset_y = hud_height + (height - hud_height - tile_size * rows) // 2
        return cls(
            tile_size=tile_size,
            offset_x=offset_x,
            offset_y=offset_y
        )
