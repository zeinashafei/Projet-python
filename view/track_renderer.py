import random

import pygame

from constants import (TILE_SIZE, LOCK_STEERING, LOCK_BRAKES, LOCK_ENGINE,
                       LOCK_INVERTED)
from model.block import Block, StartBlock, LockBlock
from model.circuit import Circuit
from model.terrain import Terrain


TERRAIN_COLORS = {
    "road": (72, 72, 80),
    "grass": (58, 150, 62),
    "dirt": (140, 92, 52),
    "ice": (178, 222, 240),
    "sand": (222, 198, 130),
    "wall": (95, 85, 80),
    "void": (12, 12, 20),
}

# Short label of each lock: written on the lock blocks, and reused by the
# HUD to show the active effects.
LOCK_LABELS = {
    LOCK_STEERING: "DIR",
    LOCK_BRAKES: "FREIN",
    LOCK_ENGINE: "MOTEUR",
    LOCK_INVERTED: "INV",
}


class TrackRenderer:
    """Draws a circuit (terrains and blocks) into a single picture.

    The circuit never changes during a race, so the picture is built once
    and then simply copied to the screen every frame.
    """

    def __init__(self):
        self.font = pygame.font.SysFont("Arial", 14, bold=True)
        self.big_font = pygame.font.SysFont("Arial", 30, bold=True)
        self.terrain_tiles: dict[str, pygame.Surface] = {}
        self.cache: dict[int, pygame.Surface] = {}

    def render(self, circuit: Circuit) -> pygame.Surface:
        """Return the picture of a circuit, building it the first time."""
        key = id(circuit)
        if key not in self.cache:
            self.cache = {key: self.build(circuit)}  # keep only one circuit
        return self.cache[key]

    def build(self, circuit: Circuit) -> pygame.Surface:
        surface = pygame.Surface((circuit.pixel_width(), circuit.pixel_height()))
        for row in circuit.grid:
            for tile in row:
                pos = (tile.col * TILE_SIZE, tile.row * TILE_SIZE)
                surface.blit(self.terrain_tile(tile.terrain), pos)
                if tile.block is not None:
                    self.draw_block(surface, tile.block, pygame.Rect(
                        pos, (TILE_SIZE, TILE_SIZE)))
        return surface

    def terrain_tile(self, terrain: Terrain) -> pygame.Surface:
        """Picture of one terrain tile, drawn once and cached."""
        if terrain.name in self.terrain_tiles:
            return self.terrain_tiles[terrain.name]
        color = TERRAIN_COLORS.get(terrain.name, (255, 0, 255))
        surface = pygame.Surface((TILE_SIZE, TILE_SIZE))
        surface.fill(color)
        rng = random.Random(terrain.name)  # same speckles on every run
        if terrain.name == "wall":
            for y in range(0, TILE_SIZE, 16):
                offset = 0 if (y // 16) % 2 == 0 else 16
                for x in range(-offset, TILE_SIZE, 32):
                    pygame.draw.rect(surface, (120, 110, 100),
                                     (x + 1, y + 1, 30, 14), border_radius=2)
        elif terrain.name != "void":
            for _ in range(40):
                shade = rng.randint(-14, 14)
                speck = tuple(max(0, min(255, c + shade)) for c in color)
                x, y = rng.randrange(TILE_SIZE), rng.randrange(TILE_SIZE)
                pygame.draw.rect(surface, speck, (x, y, 3, 3))
        if terrain.name == "ice":
            pygame.draw.line(surface, (235, 248, 255), (8, 40), (30, 18), 2)
        self.terrain_tiles[terrain.name] = surface
        return surface

    def draw_block(self, surface: pygame.Surface, block: Block,
                   rect: pygame.Rect) -> None:
        """Draw a block on top of its tile."""
        if isinstance(block, StartBlock):
            pygame.draw.rect(surface, (240, 240, 240), rect.inflate(-10, -10), 2)
            self.text(surface, str(block.player_index + 1), rect, self.big_font)
        elif block.name == "checkpoint":
            band = pygame.Surface(rect.size, pygame.SRCALPHA)
            band.fill((60, 170, 255, 90))
            surface.blit(band, rect)
            pygame.draw.rect(surface, (120, 200, 255), rect, 2)
        elif block.name == "finish":
            square = TILE_SIZE // 8
            for i in range(8):
                for j in range(8):
                    color = (240, 240, 240) if (i + j) % 2 else (20, 20, 20)
                    pygame.draw.rect(surface, color, (rect.x + i * square,
                                                      rect.y + j * square,
                                                      square, square))
        elif block.name == "boost":
            pygame.draw.rect(surface, (255, 120, 20), rect.inflate(-8, -8),
                             border_radius=8)
            cx, cy = rect.center
            pygame.draw.polygon(surface, (255, 235, 60), [
                (cx + 4, cy - 22), (cx - 12, cy + 4), (cx, cy + 4),
                (cx - 4, cy + 22), (cx + 12, cy - 4), (cx, cy - 4)])
        elif block.name == "item_box":
            box = rect.inflate(-18, -18)
            pygame.draw.rect(surface, (255, 200, 40), box, border_radius=6)
            pygame.draw.rect(surface, (200, 80, 220), box, 3, border_radius=6)
            self.text(surface, "?", box, self.big_font, (90, 40, 120))
        elif isinstance(block, LockBlock):
            pad = rect.inflate(-10, -10)
            pygame.draw.rect(surface, (200, 40, 40), pad, border_radius=6)
            pygame.draw.rect(surface, (255, 230, 230), pad, 2, border_radius=6)
            self.text(surface, LOCK_LABELS.get(block.lock, "?"), pad, self.font)
        elif block.name == "reset":
            pad = rect.inflate(-10, -10)
            pygame.draw.rect(surface, (40, 170, 80), pad, border_radius=6)
            pygame.draw.rect(surface, (220, 255, 230), pad, 2, border_radius=6)
            self.text(surface, "RESET", pad, self.font)

    @staticmethod
    def text(surface: pygame.Surface, text: str, rect: pygame.Rect,
             font: pygame.font.Font,
             color: tuple[int, int, int] = (255, 255, 255)) -> None:
        image = font.render(text, True, color)
        surface.blit(image, image.get_rect(center=rect.center))
