# Kart-Engine v2.3
from model.block import Block
from model.terrain import Terrain


class Tile:
    """One square of the circuit grid: a terrain and an optional block."""

    def __init__(self, col: int, row: int, terrain: Terrain,
                 block: Block | None = None):
        self.col = col
        self.row = row
        self.terrain = terrain
        self.block = block
