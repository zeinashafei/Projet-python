import pygame
from constants import (
    WINDOW_WIDTH, WINDOW_HEIGHT,
    COLOR_BG, COLOR_TEXT, COLOR_ACCENT, COLOR_PANEL, COLOR_PANEL_BORDER,
    GameState
)
from model.game_model import GameModel
from model.hazard import BOMB_RADIUS, FallingBomb, Hazard, PlantedBomb
from view.hud import Hud
from view.menu_view import MenuView
from view.track_renderer import TrackRenderer

BANANA_COLOR = (250, 215, 40)
BANANA_EDGE = (120, 90, 10)
BOMB_COLOR = (25, 25, 30)
FUSE_COLOR = (255, 90, 30)
SHADOW_COLOR = (0, 0, 0, 90)
# A falling bomb starts this many pixels above the ground.
FALL_HEIGHT = 160


class GameView:

    def __init__(self, screen: pygame.Surface):
        self.screen = screen
        self.font = pygame.font.SysFont("Arial", 24)
        # Islem's renderer: draws terrains and blocks once per circuit.
        self.track_renderer = TrackRenderer()
        self.hud = Hud()
        # Islem's menus: used here for the results screen.
        self.menu_view = MenuView(self.track_renderer)

    def draw(self, model: GameModel) -> None:
        self.screen.fill(COLOR_BG)
        if model.state == GameState.MENU:
            self._draw_menu(model)
        elif model.state == GameState.CIRCUIT_SELECT:
            self.menu_view.draw_circuit_select(
                self.screen, model.circuit_names, model.circuit_index,
                model.circuit_previews[model.circuit_index],
            )
        elif model.state == GameState.RACING:
            self._draw_racing(model)
        pygame.display.flip()

    def _draw_menu(self, model: GameModel) -> None:
        cx = WINDOW_WIDTH // 2

        title_surf = self.font.render(
            "Jeu de course 2D", True, COLOR_ACCENT)
        self.screen.blit(title_surf, title_surf.get_rect(center=(cx, 160)))

        options = [("JOUER (Enter)", GameState.RACING),
                   ("QUITTER (Escape)", None)]
        for i, (label, _) in enumerate(options):
            y = 320 + i * 80
            rect = pygame.Rect(cx - 140, y - 25, 280, 50)
            pygame.draw.rect(self.screen, COLOR_PANEL, rect, border_radius=8)
            pygame.draw.rect(self.screen, COLOR_PANEL_BORDER,
                             rect, 2, border_radius=8)
            text_surf = self.font.render(
                label, True, COLOR_ACCENT if i == 0 else COLOR_TEXT)
            self.screen.blit(text_surf, text_surf.get_rect(center=rect.center))

    def _draw_racing(self, model: GameModel) -> None:
        """Draw the circuit, then the hazards, then the cars on top."""
        if model.circuit is None:
            return

        self.screen.blit(self.track_renderer.render(model.circuit), (0, 0))

        for hazard in model.hazards:
            self.draw_hazard(hazard)

        for car in model.cars:
            surf, rect = car.get_rotated_sprite()
            self.screen.blit(surf, rect)

        if model.race is None:
            return
        self.hud.draw(self.screen, model)
        if model.race.is_finished:
            winner = model.race.winner
            self.menu_view.draw_results(self.screen, winner.name, winner.car.color,
                                        self.hud.result_lines(model))

    def draw_hazard(self, hazard: Hazard) -> None:
        """Draw one hazard. FallingBomb is tested first: it is also a
        PlantedBomb (inheritance), but it is drawn differently."""
        if isinstance(hazard, FallingBomb):
            self.draw_falling_bomb(hazard)
        elif isinstance(hazard, PlantedBomb):
            self.draw_planted_bomb(hazard)
        else:
            self.draw_banana(hazard)

    def draw_banana(self, hazard: Hazard) -> None:
        """A yellow banana peel lying on the track."""
        x, y = int(hazard.x), int(hazard.y)
        for dx, dy in ((-7, 4), (7, 4), (0, -6)):  # three bits of peel
            pygame.draw.ellipse(self.screen, BANANA_COLOR, (x + dx - 6, y + dy - 4, 12, 8))
            pygame.draw.ellipse(self.screen, BANANA_EDGE, (x + dx - 6, y + dy - 4, 12, 8), 1)
        pygame.draw.circle(self.screen, BANANA_COLOR, (x, y), 6)

    def draw_bomb(self, x: int, y: int, time_left: float) -> None:
        """A black bomb whose fuse blinks faster as the explosion gets close."""
        pygame.draw.circle(self.screen, BOMB_COLOR, (x, y), 12)
        pygame.draw.line(self.screen, (120, 110, 100), (x + 6, y - 9), (x + 11, y - 16), 3)
        blink_speed = 4 if time_left > 1 else 12  # blinks per second
        if int(pygame.time.get_ticks() / 1000 * blink_speed) % 2 == 0:
            pygame.draw.circle(self.screen, FUSE_COLOR, (x + 11, y - 16), 4)

    def draw_planted_bomb(self, bomb: PlantedBomb) -> None:
        """The bomb, plus a red circle showing the blast area at the end."""
        x, y = int(bomb.x), int(bomb.y)
        if bomb.time_left < 1:
            pygame.draw.circle(self.screen, FUSE_COLOR, (x, y), BOMB_RADIUS, 2)
        self.draw_bomb(x, y, bomb.time_left)

    def draw_falling_bomb(self, bomb: FallingBomb) -> None:
        """A shadow on the ground that grows while the bomb comes down."""
        x, y = int(bomb.x), int(bomb.y)
        fallen = 1 - bomb.time_left / bomb.delay  # 0 at the top, 1 on the ground
        shadow = pygame.Surface((BOMB_RADIUS * 2, BOMB_RADIUS * 2), pygame.SRCALPHA)
        radius = max(4, int(BOMB_RADIUS * fallen))
        pygame.draw.circle(shadow, SHADOW_COLOR, (BOMB_RADIUS, BOMB_RADIUS), radius)
        self.screen.blit(shadow, (x - BOMB_RADIUS, y - BOMB_RADIUS))
        height = int(FALL_HEIGHT * (1 - fallen))
        self.draw_bomb(x, y - height, bomb.time_left)
