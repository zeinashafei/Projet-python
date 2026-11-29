# Kart-Engine v2.3
from abc import ABC, abstractmethod


class Terrain(ABC):
    """Base class for every type of ground a tile can be made of. [TERRA-7]

    Each subclass sets these class attributes:
        name: identifier, also used by the view to choose a colour.
        symbol: character used for this terrain in circuit files.
        traction: multiplier applied to acceleration and braking (1 = full).
        grip: largest sideways acceleration (px/s²) the tyres can absorb
            before the car starts drifting. Multiplied by GRIP_SCALE in car.py.
        drift_friction: sideways deceleration (px/s²) while the car drifts.
        rolling_resistance: forward deceleration (px/s²) applied all the
            time, even when accelerating (soft ground like sand).
        solid: True if cars cannot drive into this terrain.
    """

    name: str = "terrain"
    symbol: str = ""
    traction: float = 1.0
    grip: float = 0.0
    drift_friction: float = 0.0
    rolling_resistance: float = 0.0
    solid: bool = False

    @abstractmethod
    def affect_car(self, car) -> None:
        """Apply this terrain's special effect to a car that is on it."""


class DrivableTerrain(Terrain):
    """Terrain that only acts on the car through its physics values. [TERRA-7]"""

    def affect_car(self, car) -> None:
        """Drivable terrains have no special effect."""


class Road(DrivableTerrain):
    """Road: high traction, hard to drift, very strong drift friction. [TERRA-7]"""

    name = "road"
    symbol = "R"
    traction = 1.0
    grip = 1200.0
    drift_friction = 1000.0


class Grass(DrivableTerrain):
    """Grass: medium traction, easy to drift, strong drift friction. [TERRA-7]"""

    name = "grass"
    symbol = "G"
    traction = 0.75
    grip = 800.0
    drift_friction = 600.0


class Dirt(DrivableTerrain):
    """Dirt: medium traction, very easy to drift, medium drift friction. [TERRA-7]"""

    name = "dirt"
    symbol = "D"
    traction = 0.6
    grip = 500.0
    drift_friction = 350.0


class Ice(DrivableTerrain):
    """Ice: low traction, almost always drifting, almost no friction. [TERRA-7]"""

    name = "ice"
    symbol = "I"
    traction = 0.3
    grip = 120.0
    drift_friction = 40.0


class Sand(DrivableTerrain):
    """Sand: soft ground that keeps slowing the car down. [TERRA-7]

    Its extra property is a rolling resistance that acts even while the
    player accelerates, which lowers the top speed on sand.
    """

    name = "sand"
    symbol = "S"
    traction = 0.7
    grip = 700.0
    drift_friction = 700.0
    rolling_resistance = 150.0


class Wall(Terrain):
    """Wall: impassable terrain; cars bounce off it. [TERRA-7]

    The collision itself is handled by GameModel.resolve_walls().
    """

    name = "wall"
    symbol = "W"
    solid = True

    def affect_car(self, car) -> None:
        """A car is never on a wall, so there is nothing to do."""


class Void(Terrain):
    """Void: sends the car back to its last checkpoint with zero speed. [TERRA-7]

    The area outside the map also counts as void.
    """

    name = "void"
    symbol = "."

    def affect_car(self, car) -> None:
        """Teleport the car back to its respawn point."""
        car.respawn()


ALL_TERRAINS = (Road, Grass, Dirt, Ice, Sand, Wall, Void)
