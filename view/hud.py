import pygame

from model.game_model import GameModel
from model.player import Player
from model.race_manager import RaceManager
from constants import (COLOR_ACCENT, COLOR_PANEL, COLOR_PANEL_BORDER,
                       COLOR_TEXT, LOCK_BRAKES, LOCK_ENGINE, LOCK_INVERTED,
                       LOCK_STEERING, WINDOW_WIDTH, WINDOW_HEIGHT,
                       PANEL_WIDTH, PANEL_HEIGHT, MARGIN,
                       GO_DURATION, EFFECT_COLOR
)



# Same short labels as the lock blocks drawn by the TrackRenderer.
LOCK_LABELS = {
    LOCK_STEERING: "DIR",
    LOCK_BRAKES: "FREIN",
    LOCK_ENGINE: "MOTEUR",
    LOCK_INVERTED: "INV",
}


def format_time(seconds: float) -> str:
    """Race time as minutes:seconds.hundredths, e.g. 83.456 -> '1:23.46'.

    We count in whole hundredths first, so that 59.999 s gives '1:00.00'
    and never '0:60.00'.
    """
    hundredths = round(seconds * 100)
    minutes, rest = divmod(hundredths, 60 * 100)
    return f"{minutes}:{rest / 100:05.2f}"


class Hud:
    """Heads-up display drawn over the race: one panel per player (lap,
    item, effects), the timer, the countdown and the final results."""

    def __init__(self):
        self.font = pygame.font.SysFont("Arial", 18, bold=True)
        self.small = pygame.font.SysFont("Arial", 15)
        self.timer_font = pygame.font.SysFont("Arial", 26, bold=True)
        self.big_font = pygame.font.SysFont("Arial", 120, bold=True)

    def draw(self, screen: pygame.Surface, model: GameModel) -> None:
        race = model.race
        for player in model.players:
            self.draw_player_panel(screen, player, race)
        self.draw_timer(screen, race)
        self.draw_countdown(screen, race)

    def draw_player_panel(self, screen: pygame.Surface, player: Player,
                          race: RaceManager) -> None:
        """Panel in a top corner: player 1 on the left, player 2 on the right."""
        if player.index == 0:
            x = MARGIN
        else:
            x = WINDOW_WIDTH - PANEL_WIDTH - MARGIN
        panel = pygame.Rect(x, MARGIN, PANEL_WIDTH, PANEL_HEIGHT)
        self.draw_panel(screen, panel, player.car.color)

        if player.finished:
            status = f"Arrivé : {format_time(player.finish_time)}"
        else:
            status = f"Tour {race.current_lap(player)}/{race.laps}"
        title = self.font.render(f"{player.name}  ·  {status}", True,
                                 player.car.color)
        screen.blit(title, (panel.x + 10, panel.y + 6))

        item = player.item.name if player.item is not None else "aucun"
        line = self.small.render(f"Objet : {item}", True, COLOR_TEXT)
        screen.blit(line, (panel.x + 10, panel.y + 31))

        effects = self.effects_text(player)
        if effects:
            text = self.small.render(effects, True, EFFECT_COLOR)
            screen.blit(text, text.get_rect(topright=(panel.right - 10,
                                                      panel.y + 31)))

    @staticmethod
    def effects_text(player: Player) -> str:
        """Short names of the effects on the car: boost and locks."""
        car = player.car
        effects = []
        if player.is_invulnerable:
            effects.append("ÉTOILE")
        if car.boost_timer > 0:
            effects.append("BOOST")
        for lock in car.locks:
            effects.append(LOCK_LABELS.get(lock, lock))
        return " ".join(effects)

    def draw_timer(self, screen: pygame.Surface, race: RaceManager) -> None:
        """Race time, at the top in the middle."""
        panel = pygame.Rect(0, MARGIN, 130, 40)
        panel.centerx = WINDOW_WIDTH // 2
        self.draw_panel(screen, panel, COLOR_PANEL_BORDER)
        text = self.timer_font.render(format_time(race.elapsed), True, COLOR_TEXT)
        screen.blit(text, text.get_rect(center=panel.center))

    def draw_countdown(self, screen: pygame.Surface, race: RaceManager) -> None:
        """Big 3, 2, 1 in the middle, then 'GO !' for a moment."""
        if race.is_running and race.elapsed < GO_DURATION:
            label = "GO !"
        elif not race.is_running and not race.is_finished:
            label = str(race.countdown_number)
        else:
            return
        center = (WINDOW_WIDTH // 2, WINDOW_HEIGHT // 2)
        shadow = self.big_font.render(label, True, (0, 0, 0))
        screen.blit(shadow, shadow.get_rect(center=(center[0] + 4, center[1] + 4)))
        text = self.big_font.render(label, True, COLOR_ACCENT)
        screen.blit(text, text.get_rect(center=center))

    @staticmethod
    def result_lines(model: GameModel) -> list[str]:
        """One line per player for the results screen."""
        lines = []
        for player in model.players:
            if player.finished:
                result = format_time(player.finish_time)
            else:
                result = f"tour {model.race.current_lap(player)}/{model.race.laps}"
            lines.append(f"{player.name} : {result}")
        return lines

    @staticmethod
    def draw_panel(screen: pygame.Surface, rect: pygame.Rect,
                   border_color: tuple[int, int, int]) -> None:
        """Half-transparent dark box with a coloured border."""
        box = pygame.Surface(rect.size, pygame.SRCALPHA)
        box.fill((*COLOR_PANEL, 210))
        screen.blit(box, rect.topleft)
        pygame.draw.rect(screen, border_color, rect, 2, border_radius=6)
