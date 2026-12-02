# Kart-Engine v2.3
import pygame

from constants import (
    WINDOW_WIDTH, WINDOW_HEIGHT, COLOR_TEXT, COLOR_DIM, COLOR_ACCENT,
    COLOR_PANEL, COLOR_PANEL_BORDER, COLOR_OK,
)
from model.car_type import CAR_TYPES
from model.game_model import GameModel
from view.car_renderer import CarRenderer
from view.hud import format_time
from view.track_renderer import TrackRenderer


MAIN_MENU_LABELS = {"play": "JOUER", "quit": "QUITTER"}
PAUSE_MENU_LABELS = {"resume": "REPRENDRE", "menu": "MENU PRINCIPAL"}

# (label, attribute of CarType) shown as bars in the car selection
CAR_STATS = [("Accélération", "acceleration"), ("Maniabilité", "handling"),
             ("Aérodynamisme", "aerodynamics"), ("Adhérence", "tyre_grip")]


class MenuView:
    """Draws every screen that is not the race itself."""

    def __init__(self, car_renderer: CarRenderer, track_renderer: TrackRenderer):
        self.car_renderer = car_renderer
        self.track_renderer = track_renderer
        self.title_font = pygame.font.SysFont("Arial", 56, bold=True)
        self.font = pygame.font.SysFont("Arial", 26, bold=True)
        self.small = pygame.font.SysFont("Arial", 17)
        self.preview_circuit = None
        self.preview: pygame.Surface | None = None

    # ----- Helpers -----

    def centered(self, screen: pygame.Surface, text: str, y: int,
                 font: pygame.font.Font, color=COLOR_TEXT) -> None:
        image = font.render(text, True, color)
        screen.blit(image, image.get_rect(center=(WINDOW_WIDTH // 2, y)))

    def button(self, screen: pygame.Surface, label: str, center: tuple[int, int],
               selected: bool, width: int = 320) -> None:
        rect = pygame.Rect(0, 0, width, 54)
        rect.center = center
        pygame.draw.rect(screen, COLOR_PANEL, rect, border_radius=10)
        border = COLOR_ACCENT if selected else COLOR_PANEL_BORDER
        pygame.draw.rect(screen, border, rect, 3, border_radius=10)
        color = COLOR_ACCENT if selected else COLOR_TEXT
        image = self.font.render(label, True, color)
        screen.blit(image, image.get_rect(center=rect.center))

    def hint(self, screen: pygame.Surface, text: str) -> None:
        self.centered(screen, text, WINDOW_HEIGHT - 30, self.small, COLOR_DIM)

    def dim_background(self, screen: pygame.Surface, alpha: int = 170) -> None:
        veil = pygame.Surface((WINDOW_WIDTH, WINDOW_HEIGHT), pygame.SRCALPHA)
        veil.fill((0, 0, 0, alpha))
        screen.blit(veil, (0, 0))

    # ----- Screens -----

    def draw_main_menu(self, screen: pygame.Surface, model: GameModel) -> None:
        self.centered(screen, "KART ENGINE", 170, self.title_font, COLOR_ACCENT)
        self.centered(screen, "Jeu de course 2D à deux joueurs", 225, self.small,
                      COLOR_DIM)
        for i, option in enumerate(model.MAIN_MENU):
            self.button(screen, MAIN_MENU_LABELS[option],
                        (WINDOW_WIDTH // 2, 340 + i * 80), i == model.menu_index)
        self.hint(screen, "Haut/Bas : choisir · Entrée : valider · Échap : quitter")

    def draw_circuit_select(self, screen: pygame.Surface,
                            model: GameModel) -> None:
        self.centered(screen, "Choix du circuit", 70, self.font, COLOR_ACCENT)
        for i, name in enumerate(model.circuit_names):
            self.button(screen, name, (200, 180 + i * 70),
                        i == model.circuit_index, width=280)

        preview = self.circuit_preview(model)
        frame = preview.get_rect(topleft=(400, 140))
        screen.blit(preview, frame)
        pygame.draw.rect(screen, COLOR_PANEL_BORDER, frame.inflate(6, 6), 3)
        info = f"{model.circuit.laps} tours · {model.circuit.checkpoint_count} points de passage"
        self.centered_at(screen, info, (frame.centerx, frame.bottom + 25))
        self.hint(screen, "Haut/Bas : choisir · Entrée : valider · Échap : retour")

    def centered_at(self, screen: pygame.Surface, text: str,
                    center: tuple[int, int]) -> None:
        image = self.small.render(text, True, COLOR_TEXT)
        screen.blit(image, image.get_rect(center=center))

    def circuit_preview(self, model: GameModel) -> pygame.Surface:
        """Small picture of the selected circuit (rebuilt when it changes)."""
        if self.preview_circuit is not model.circuit:
            full = self.track_renderer.build(model.circuit)
            self.preview = pygame.transform.smoothscale(full, (576, 432))
            self.preview_circuit = model.circuit
        return self.preview

    def draw_car_select(self, screen: pygame.Surface, model: GameModel) -> None:
        self.centered(screen, "Choix des voitures", 60, self.font, COLOR_ACCENT)
        keys = [("Q / D", "Espace"), ("Gauche / Droite", "Entrée")]
        for index in range(2):
            center_x = WINDOW_WIDTH // 4 + index * WINDOW_WIDTH // 2
            car_type = CAR_TYPES[model.car_choices[index]]
            ready = model.car_ready[index]

            panel = pygame.Rect(0, 0, 420, 560)
            panel.midtop = (center_x, 100)
            pygame.draw.rect(screen, COLOR_PANEL, panel, border_radius=12)
            pygame.draw.rect(screen, COLOR_OK if ready else car_type.color,
                             panel, 3, border_radius=12)

            image = self.font.render(f"Joueur {index + 1}", True, COLOR_TEXT)
            screen.blit(image, image.get_rect(center=(center_x, 130)))
            self.car_renderer.draw_preview(screen, car_type, (center_x, 250), 2.6)
            name = self.font.render(f"<  {car_type.name}  >", True,
                                    car_type.color)
            screen.blit(name, name.get_rect(center=(center_x, 385)))

            for i, (label, attr) in enumerate(CAR_STATS):
                y = 430 + i * 36
                screen.blit(self.small.render(label, True, COLOR_TEXT),
                            (panel.x + 30, y))
                bar = pygame.Rect(panel.x + 190, y + 3, 190, 14)
                pygame.draw.rect(screen, (50, 50, 70), bar, border_radius=4)
                filled = bar.copy()
                filled.width = int(bar.width * min(1.0, getattr(car_type, attr) / 1.5))
                pygame.draw.rect(screen, COLOR_ACCENT, filled, border_radius=4)

            change, confirm = keys[index]
            status = "PRÊT !" if ready else f"{change} : changer · {confirm} : prêt"
            color = COLOR_OK if ready else COLOR_DIM
            image = self.small.render(status, True, color)
            screen.blit(image, image.get_rect(center=(center_x, 630)))
        self.hint(screen, "La course démarre quand les deux joueurs sont prêts · Échap : retour")

    def draw_pause(self, screen: pygame.Surface, model: GameModel) -> None:
        self.dim_background(screen)
        self.centered(screen, "PAUSE", 230, self.title_font, COLOR_ACCENT)
        for i, option in enumerate(model.PAUSE_MENU):
            self.button(screen, PAUSE_MENU_LABELS[option],
                        (WINDOW_WIDTH // 2, 360 + i * 80), i == model.menu_index)

    def draw_results(self, screen: pygame.Surface, model: GameModel) -> None:
        self.dim_background(screen)
        race = model.race
        winner = race.winner
        self.centered(screen, f"{winner.name} gagne !", 230, self.title_font,
                      winner.car.car_type.color)
        for i, player in enumerate(model.players):
            if player in race.finish_times:
                result = format_time(race.finish_times[player])
            else:
                result = f"tour {race.current_lap(player)}/{race.laps_required}"
            self.centered(screen, f"{player.name} ({player.car.car_type.name}) : {result}",
                          330 + i * 45, self.font)
        self.hint(screen, "Entrée : retour au menu")
