from pathlib import Path

from constants import GRID_COLS, GRID_ROWS
from model.block import (SIMPLE_BLOCKS, Block, Checkpoint, FinishLine,
                         StartBlock)
from model.circuit import Circuit
from model.terrain import ALL_TERRAINS
from model.tile import Tile

CIRCUITS_DIR = Path(__file__).resolve().parent.parent / "circuits"
COMMENT_PREFIX = "#"
TERRAIN_TITLE = "terrain:"
BLOCKS_TITLE = "blocks:"
EMPTY_BLOCK = "."
START_SYMBOLS = {"1": 0, "2": 1}
# Cells that touch a cell: right, left, down, up (no diagonals).
NEIGHBOURS = ((1, 0), (-1, 0), (0, 1), (0, -1))

# One shared object per terrain type: every road tile points to the same Road.
TERRAINS_BY_SYMBOL = {terrain.symbol: terrain() for terrain in ALL_TERRAINS}
# Block classes, not objects: each tile gets its own block (it knows its cell).
BLOCKS_BY_SYMBOL = {block.symbol: block for block in SIMPLE_BLOCKS}


class CircuitFormatError(Exception):
    """Raised when a circuit file does not follow the expected format."""


def load_circuit(path: Path) -> Circuit:
    """Read a circuit file and build the matching Circuit.

    File format (lines starting with '#' are comments):
        name: <name>
        laps: <number of laps>
        start_angle: <degrees, 0 = right, 90 = up>   (optional, 0 by default)
        terrain:
        GRID_ROWS lines of GRID_COLS terrain symbols
        blocks:
        GRID_ROWS lines of GRID_COLS block symbols ("." means no block)
    """
    lines = [line.strip() for line in path.read_text(encoding="utf-8").splitlines()]
    sections = split_sections(lines)
    for title in (TERRAIN_TITLE, BLOCKS_TITLE):
        if title not in sections:
            raise CircuitFormatError(f"{path.name}: missing '{title}' line")
    header = sections["header"]
    terrain_rows = sections[TERRAIN_TITLE]
    block_rows = sections[BLOCKS_TITLE]

    settings = read_header(header, path.name)
    check_grid_shape(terrain_rows, "terrain", path.name)
    check_grid_shape(block_rows, "block", path.name)

    grid = []
    start_cells = {}
    for row in range(GRID_ROWS):
        tiles = []
        for col in range(GRID_COLS):
            terrain_symbol = terrain_rows[row][col]
            if terrain_symbol not in TERRAINS_BY_SYMBOL:
                raise CircuitFormatError(
                    f"{path.name}: unknown terrain '{terrain_symbol}' "
                    f"at column {col}, row {row}")
            block = make_block(block_rows[row][col], col, row, path.name)
            if isinstance(block, StartBlock):
                start_cells[block.player_index] = (col, row)
            tiles.append(Tile(col, row, TERRAINS_BY_SYMBOL[terrain_symbol],
                              block))
        grid.append(tiles)

    if len(start_cells) != len(START_SYMBOLS):
        raise CircuitFormatError(
            f"{path.name}: the block grid needs one '1' and one '2'")
    if not any(isinstance(tile.block, FinishLine)
               for tiles in grid for tile in tiles):
        raise CircuitFormatError(f"{path.name}: the circuit has no finish line")

    gate_count = assign_gate_ids(grid)
    return Circuit(settings["name"], int(settings["laps"]), grid, start_cells,
                   gate_count, int(settings["start_angle"]))


def make_block(symbol: str, col: int, row: int,
               file_name: str) -> Block | None:
    """Create the block written as `symbol` at (col, row), or None."""
    if symbol == EMPTY_BLOCK:
        return None
    if symbol in START_SYMBOLS:
        return StartBlock(col, row, START_SYMBOLS[symbol])
    if symbol in BLOCKS_BY_SYMBOL:
        return BLOCKS_BY_SYMBOL[symbol](col, row)
    raise CircuitFormatError(
        f"{file_name}: unknown block '{symbol}' at column {col}, row {row}")


def assign_gate_ids(grid: list[list[Tile]]) -> int:
    """Group touching checkpoint tiles into gates and number them 0, 1, 2...

    A gate is usually a line of checkpoint tiles across the track: the car
    only drives over one of them, but that must count for the whole gate.
    Return the number of gates.
    """
    gate_count = 0
    for tiles in grid:
        for tile in tiles:
            if is_free_checkpoint(tile):
                fill_gate(grid, tile, gate_count)
                gate_count += 1
    return gate_count


def fill_gate(grid: list[list[Tile]], first_tile: Tile, gate_id: int) -> None:
    """Give gate_id to first_tile and every checkpoint connected to it.

    Flood fill: keep a list of tiles to visit; each checkpoint visited gets
    the id and adds its four neighbours to the list. It stops by itself
    when no connected checkpoint is left without an id.
    """
    rows, cols = len(grid), len(grid[0])
    to_visit = [first_tile]
    while to_visit:
        tile = to_visit.pop()
        if not is_free_checkpoint(tile):
            continue
        tile.block.gate_id = gate_id
        for d_col, d_row in NEIGHBOURS:
            col, row = tile.col + d_col, tile.row + d_row
            if 0 <= row < rows and 0 <= col < cols:
                to_visit.append(grid[row][col])


def is_free_checkpoint(tile: Tile) -> bool:
    """True if the tile holds a checkpoint that has no gate id yet."""
    return isinstance(tile.block, Checkpoint) and tile.block.gate_id == -1


def split_sections(lines: list[str]) -> dict[str, list[str]]:
    """Sort the useful lines into the sections 'header', 'terrain:', 'blocks:'.

    Empty lines and comments are skipped. Everything before the first title
    line is the header; a title line ('terrain:' or 'blocks:') starts a new
    section.
    """
    sections = {"header": []}
    current = "header"
    for line in lines:
        if not line or line.startswith(COMMENT_PREFIX):
            continue
        if line in (TERRAIN_TITLE, BLOCKS_TITLE):
            current = line
            sections[current] = []
        else:
            sections[current].append(line)
    return sections


def read_header(header: list[str], file_name: str) -> dict[str, str]:
    """Read the 'key: value' lines and check name, laps and start_angle."""
    settings = {"start_angle": "0"}
    for line in header:
        key, _, value = line.partition(":")
        settings[key.strip()] = value.strip()
    for key in ("name", "laps"):
        if key not in settings:
            raise CircuitFormatError(f"{file_name}: missing '{key}:' line")
    if not settings["laps"].isdigit() or int(settings["laps"]) < 1:
        raise CircuitFormatError(f"{file_name}: laps must be a positive number")
    if not settings["start_angle"].lstrip("-").isdigit():
        raise CircuitFormatError(f"{file_name}: start_angle must be a number")
    return settings


def check_grid_shape(rows: list[str], kind: str, file_name: str) -> None:
    """Check that a grid has GRID_ROWS lines of GRID_COLS characters."""
    if len(rows) != GRID_ROWS:
        raise CircuitFormatError(
            f"{file_name}: the {kind} grid has {len(rows)} lines "
            f"instead of {GRID_ROWS}")
    for row, line in enumerate(rows):
        if len(line) != GRID_COLS:
            raise CircuitFormatError(
                f"{file_name}: line {row} of the {kind} grid has "
                f"{len(line)} characters instead of {GRID_COLS}")
