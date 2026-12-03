import math
from abc import ABC, abstractmethod

from constants import FPS

# Distance (pixels) under which a car runs over a banana peel.
BANANA_RADIUS = 20
# Distance (pixels) under which a car is caught by an explosion.
BOMB_RADIUS = 80
# Time (seconds) before a bomb explodes.
PLANTED_BOMB_DELAY = 2.0
FALLING_BOMB_DELAY = 0.6


class Hazard(ABC):
    """Something left on the track by an item (banana peel, bomb...).

    A hazard has a position and stays on the track while `alive` is True.
    The GameModel calls update() at every frame and removes the hazards
    that are no longer alive.
    """

    name: str = "hazard"

    def __init__(self, x: float, y: float):
        self.x = x
        self.y = y
        self.alive = True

    def is_near(self, car, radius: float) -> bool:
        """True if the centre of `car` is closer than `radius` pixels."""
        return math.hypot(car.x - self.x, car.y - self.y) < radius

    @abstractmethod
    def update(self, world) -> None:
        """Advance one frame: react to the cars around."""


class BananaPeel(Hazard):
    """Banana peel: the first car to drive over it slips, then it is gone."""

    name = "banana"

    def update(self, world) -> None:
        for player in world.players:
            if self.is_near(player.car, BANANA_RADIUS):
                player.car.hit_by_banana()
                self.alive = False
                return


class PlantedBomb(Hazard):
    """Bomb lying on the track: after `delay` seconds it explodes and stops
    every car closer than BOMB_RADIUS."""

    name = "bomb"
    delay = PLANTED_BOMB_DELAY

    def __init__(self, x: float, y: float):
        super().__init__(x, y)
        self.timer = self.delay * FPS  # frames left before the explosion

    @property
    def time_left(self) -> float:
        """Seconds before the explosion (for the view)."""
        return self.timer / FPS

    def update(self, world) -> None:
        self.timer -= 1
        if self.timer <= 0:
            self.explode(world)

    def explode(self, world) -> None:
        """Stop every car in the blast, then disappear."""
        for player in world.players:
            if self.is_near(player.car, BOMB_RADIUS):
                player.car.hit_by_bomb()
        self.alive = False


class FallingBomb(PlantedBomb):
    """Bomb thrown by the blue shell, falling from the sky onto a car.

    It explodes exactly like a planted bomb; only the delay changes (the
    time it takes to fall), so it inherits everything from PlantedBomb.
    """

    name = "falling_bomb"
    delay = FALLING_BOMB_DELAY
