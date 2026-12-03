from constants import TILE_SIZE
from model.terrain import Terrain, Void
from model.tile import Tile


class Circuit:
    """A race track: a grid of tiles and the settings read from its file."""

    # tout ce qui est dehors est du void
    OUTSIDE = Void()

    def __init__(self, name: str, laps: int, grid: list[list[Tile]],
                 start_cells: dict[int, tuple[int, int]], gate_count: int,
                 start_angle: int = 0):
        """Store the grid (a list of rows) and the race settings.

        start_cells maps a player index (0 or 1) to its (col, row) cell.
        gate_count is the number of checkpoint gates to pass in each lap.
        start_angle is the direction the cars face at the start, in degrees
        (0 = right, 90 = up, 180 = left, 270 = down).
        """
        self.name = name # nom du circuit 
        self.laps = laps # nombre de tours
        self.grid = grid
        self.rows = len(grid)
        self.cols = len(grid[0]) if grid else 0
        self.start_cells = start_cells # case de depart de chaque joueuer
        self.gate_count = gate_count # porte  a franchir par chque joueur
        self.start_angle = start_angle

    def get_tile(self, col: int, row: int) -> Tile | None:
        """Return the tile at (col, row), or None outside the grid."""
        if 0 <= row < self.rows and 0 <= col < self.cols:
            return self.grid[row][col]
        return None

    def get_tile_at_pixel(self, px: float, py: float) -> Tile | None:
        """Return the tile containing the pixel (px, py), or None outside."""
        col = int(px // TILE_SIZE)
        row = int(py // TILE_SIZE)
        return self.get_tile(col, row)

    def terrain_at(self, px: float, py: float) -> Terrain:
        """
        /// pour Zeina 
        
        Return le terrain sous le pixel (px, py).

        en dehors du map, return le vide.
        """
        tile = self.get_tile_at_pixel(px, py)
        if tile is None:
            return self.OUTSIDE
        return tile.terrain

    def start_cell(self, player_index: int) -> tuple[int, int]:
        """Return the (col, row) start cell of a player."""
        return self.start_cells[player_index]

    def pixel_width(self) -> int:
        """Width of the circuit in pixels."""
        return self.cols * TILE_SIZE

    def pixel_height(self) -> int:
        """Height of the circuit in pixels."""
        return self.rows * TILE_SIZE
