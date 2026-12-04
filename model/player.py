from model.car import Car


class Player:
    """One of the two people in the race.

    A player owns a car (composition) and keeps its own race progress:
    laps done, checkpoint gates passed during the current lap, finish time
    and the item it holds. The race rules themselves (when a lap counts,
    who wins) live in RaceManager; Player only stores the data.
    """

    def __init__(self, index: int, car: Car):
        self.index = index
        self.car = car
        self.item = None
        self.laps_done = 0
        # Ids du gate durant le meme lap. 
        # un set puisque passer le meme point deux fois n'en fait qu'un
        self.gates_passed: set[int] = set()
        self.finish_time: float | None = None
        # Cell the car was on at the previous frame, used to notice when it
        # enters a new tile (blocks react only once, on entering).
        self.last_cell: tuple[int, int] | None = None
        # Frames left of the star: while > 0, bananas and bombs do nothing.
        self.star_timer = 0

    @property
    def name(self) -> str:
        """affichage du joueur : 'Joueur 1' or 'Joueur 2'."""
        return f"Joueur {self.index + 1}"

    @property
    def finished(self) -> bool:
        """True once the player has completed every lap."""
        return self.finish_time is not None

    @property
    def is_invulnerable(self) -> bool:
        """True while the star is active."""
        return self.star_timer > 0

    def has_passed_all_gates(self, gate_count: int) -> bool:
        """True if every checkpoint gate was passed during this lap."""
        return len(self.gates_passed) == gate_count

    def start_new_lap(self) -> None:
        """Count a finished lap and forget the gates passed during it."""
        self.laps_done += 1
        self.gates_passed.clear()
