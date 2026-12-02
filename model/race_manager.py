import math

from constants import FPS
from model.player import Player

COUNTDOWN_SECONDS = 3
# vue que les ordi stocke les nombre en virgule le clacul ne tombe pas juste
TIME_EPSILON = 1e-9


class RacePhase:
    """The three moments of a race, in order."""

    COUNTDOWN = "countdown"
    RUNNING = "running"
    FINISHED = "finished"


class RaceManager:
    """Race rules: countdown, checkpoints, laps, timer and winner.

    The blocks call pass_checkpoint() and cross_finish_line() through
    world.race; RaceManager decides whether that counts. The players only
    store their progress (see Player).
    """

    def __init__(self, players: list[Player], laps: int, gate_count: int):
        self.players = players
        self.laps = laps
        self.gate_count = gate_count
        self.phase = RacePhase.COUNTDOWN
        self.countdown = float(COUNTDOWN_SECONDS)
        self.elapsed = 0.0
        self.winner: Player | None = None

    @property
    def is_running(self) -> bool:
        """True while the cars are allowed to race."""
        return self.phase == RacePhase.RUNNING

    @property
    def is_finished(self) -> bool:
        """True once every player has crossed the line for the last time."""
        return self.phase == RacePhase.FINISHED

    @property
    def countdown_number(self) -> int:
        """Number to show during the countdown: 3, 2, 1."""
        return math.ceil(self.countdown)

    def update(self, dt: float = 1 / FPS) -> None:
        """Move time forward by dt seconds (one frame by default)."""
        if self.phase == RacePhase.COUNTDOWN:
            self.countdown -= dt
            if self.countdown <= TIME_EPSILON:
                self.countdown = 0.0
                self.phase = RacePhase.RUNNING
        elif self.phase == RacePhase.RUNNING:
            self.elapsed += dt

    def pass_checkpoint(self, player: Player, gate_id: int) -> None:
        """Remember that player went through checkpoint gate gate_id."""
        if not self.is_running or player.finished:
            return
        player.gates_passed.add(gate_id)

    def cross_finish_line(self, player: Player) -> None:
        """Count a lap, but only if every gate was passed during it.

        This is what stops cheating: turning around and crossing the line
        again does nothing, because the set of gates passed is empty.
        """
        if not self.is_running or player.finished:
            return
        if not player.has_passed_all_gates(self.gate_count):
            return
        player.start_new_lap()
        if player.laps_done >= self.laps:
            self.finish(player)

    def finish(self, player: Player) -> None:
        """Stop player's timer; the first one to finish wins."""
        player.finish_time = self.elapsed
        if self.winner is None:
            self.winner = player
        if all(other.finished for other in self.players):
            self.phase = RacePhase.FINISHED

    def current_lap(self, player: Player) -> int:
        """Lap the player is driving, for the HUD (1 to laps)."""
        return min(player.laps_done + 1, self.laps)
