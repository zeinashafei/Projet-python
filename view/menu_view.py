import pygame

from constants import (
    WINDOW_WIDTH, WINDOW_HEIGHT,
    COLOR_TEXT, COLOR_ACCENT, COLOR_PANEL, COLOR_PANEL_BORDER,
)
from view.track_renderer import TrackRenderer


COLOR_DIM = (150, 150, 170)   # hints and secondary text

MAIN_MENU_LABELS = ["JOUER", "QUITTER"]
PAUSE_MENU_LABELS = ["REPRENDRE", "MENU PRINCIPAL"]


class MenuView:
    """Draws every screen that is not the race itself.

    Each screen receives simple values (texts, colours, selected index)
    instead of reading the model directly, so it does not depend on how
    the game model is organised. The controller or the game view passes
    them in.
    """

    def __init__(self, track_renderer: TrackRenderer | None = None):
        self.track_renderer = track_renderer or TrackRenderer()
        self.title_font = pygame.font.SysFont("Arial", 56, bold=True)
        self.font = pygame.font.SysFont("Arial", 26, bold=True)
        self.small = pygame.font.SysFont("Arial", 17)
        self.preview_circuit = None
        self.preview: pygame.Surface | None = None

    # ----- Helpers -----

    def centered(self, screen: pygame.Surface, text: str, y: int,
                 font: pygame.font.Font, color=COLOR_TEXT) -> None:
        """Draw text centred horizontally at height y."""
        image = font.render(text, True, color)
        screen.blit(image, image.get_rect(center=(WINDOW_WIDTH // 2, y)))

    def centered_at(self, screen: pygame.Surface, text: str,
                    center: tuple[int, int], color=COLOR_TEXT) -> None:
        """Draw small text centred on a point."""
        image = self.small.render(text, True, color)
        screen.blit(image, image.get_rect(center=center))

    def button(self, screen: pygame.Surface, label: str,
               center: tuple[int, int], selected: bool, width: int = 320) -> None:
        """Draw a button; the selected one is highlighted in yellow."""
        rect = pygame.Rect(0, 0, width, 54)
        rect.center = center
        pygame.draw.rect(screen, COLOR_PANEL, rect, border_radius=10)
        border = COLOR_ACCENT if selected else COLOR_PANEL_BORDER
        pygame.draw.rect(screen, border, rect, 3, border_radius=10)
        color = COLOR_ACCENT if selected else COLOR_TEXT
        image = self.font.render(label, True, color)
        screen.blit(image, image.get_rect(center=rect.center))

    def hint(self, screen: pygame.Surface, text: str) -> None:
        """Draw a line of help at the bottom of the screen."""
        self.centered(screen, text, WINDOW_HEIGHT - 30, self.small, COLOR_DIM)

    @staticmethod
    def dim_background(screen: pygame.Surface, alpha: int = 170) -> None:
        """Darken whatever is already on the screen (used over the race)."""
        veil = pygame.Surface((WINDOW_WIDTH, WINDOW_HEIGHT), pygame.SRCALPHA)
        veil.fill((0, 0, 0, alpha))
        screen.blit(veil, (0, 0))

    # ----- Screens -----

    def draw_main_menu(self, screen: pygame.Surface, selected: int = 0) -> None:
        """Title and the PLAY / QUIT buttons."""
        self.centered(screen, "KART ENGINE", 170, self.title_font, COLOR_ACCENT)
        self.centered(screen, "Jeu de course 2D à deux joueurs", 225,
                      self.small, COLOR_DIM)
        for i, label in enumerate(MAIN_MENU_LABELS):
            self.button(screen, label, (WINDOW_WIDTH // 2, 340 + i * 80),
                        i == selected)
        self.hint(screen, "Entrée : jouer · Échap : quitter")

    def draw_circuit_select(self, screen: pygame.Surface, names: list[str],
                            selected: int, circuit=None) -> None:
        """List of circuit names, and a preview of `circuit` if given.

        `circuit` is the selected Circuit (with a grid of Tile objects),
        shown as a small picture with its laps and checkpoint gates.
        """
        self.centered(screen, "Choix du circuit", 70, self.font, COLOR_ACCENT)
        for i, name in enumerate(names):
            self.button(screen, name, (200, 180 + i * 70), i == selected, width=280)

        if circuit is not None:
            preview = self.circuit_preview(circuit)
            frame = preview.get_rect(topleft=(400, 140))
            screen.blit(preview, frame)
            pygame.draw.rect(screen, COLOR_PANEL_BORDER, frame.inflate(6, 6), 3)
            info = (f"{circuit.laps} tours · "
                    f"{circuit.gate_count} points de passage")
            self.centered_at(screen, info, (frame.centerx, frame.bottom + 25))
        self.hint(screen, "Haut/Bas : choisir · Entrée : valider · Échap : retour")

    def circuit_preview(self, circuit) -> pygame.Surface:
        """Small picture of a circuit, rebuilt only when the circuit changes."""
        if self.preview_circuit is not circuit:
            full = self.track_renderer.build(circuit)
            self.preview = pygame.transform.smoothscale(full, (576, 432))
            self.preview_circuit = circuit
        return self.preview

    def draw_pause(self, screen: pygame.Surface, selected: int = 0) -> None:
        """Darkened race with the RESUME / MAIN MENU buttons."""
        self.dim_background(screen)
        self.centered(screen, "PAUSE", 230, self.title_font, COLOR_ACCENT)
        for i, label in enumerate(PAUSE_MENU_LABELS):
            self.button(screen, label, (WINDOW_WIDTH // 2, 360 + i * 80),
                        i == selected)

    def draw_results(self, screen: pygame.Surface, winner: str,
                     winner_color: tuple[int, int, int], lines: list[str]) -> None:
        """Darkened race with the winner's name and one line per player.

        lines: e.g. ["Joueur 1 : 1:23.45", "Joueur 2 : tour 3/3"].
        """
        self.dim_background(screen)
        self.centered(screen, f"{winner} gagne !", 230, self.title_font, winner_color)
        for i, line in enumerate(lines):
            self.centered(screen, line, 330 + i * 45, self.font)
        self.hint(screen, "Entrée : retour au menu")
