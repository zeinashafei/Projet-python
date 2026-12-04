from abc import ABC, abstractmethod


class Terrain(ABC):
    """Base class for every type of ground a tile can be made of.

    The car's physics (model/car.py) works per frame: speeds are in pixels
    per frame. The values below use the same units.

    Each subclass sets these class attributes:
        name: identifier, also used by the view to choose a colour.
        symbol: character used for this terrain in circuit files.
        traction: multiplier applied to acceleration and braking
            (1 = full power, 0.3 = 30 %).
        grip: largest sideways speed (pixels per frame) the tyres can
            hold before the car starts drifting. Lower = drifts more easily.
        drift_friction: share of the sideways speed removed each frame
            while the car drifts (between 0 and 1). Lower = slides longer.
        rolling_resistance: extra share of the speed lost each frame, even
            when accelerating (between 0 and 1). Only soft ground has one.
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
    """Terrain that only acts on the car through its physics values."""

    def affect_car(self, car) -> None:
        """Drivable terrains have no special effect."""


class Road(DrivableTerrain):
    """Road: full traction, hard to drift, strongest drift friction."""

    name = "road"
    symbol = "R"
    traction = 1.0
    grip = 0.15
    drift_friction = 0.08


class Grass(DrivableTerrain):
    """Grass: medium traction, easier to drift than the road."""

    name = "grass"
    symbol = "G"
    traction = 0.75
    grip = 0.10
    drift_friction = 0.05


class Dirt(DrivableTerrain):
    """Dirt: medium traction, very easy to drift, medium drift friction."""

    name = "dirt"
    symbol = "D"
    traction = 0.6
    grip = 0.07
    drift_friction = 0.035


class Ice(DrivableTerrain):
    """Ice: low traction, almost always drifting, almost no friction."""

    name = "ice"
    symbol = "I"
    traction = 0.3
    grip = 0.02
    drift_friction = 0.008


class Sand(DrivableTerrain):
    """Sand: soft ground that keeps slowing the car down.

    Its extra property is a rolling resistance that acts even while the
    player accelerates, which lowers the top speed on sand.
    """

    name = "sand"
    symbol = "S"
    traction = 0.7
    grip = 0.09
    drift_friction = 0.06
    rolling_resistance = 0.004


class Wall(Terrain):
    """Wall: impassable terrain; cars bounce off it.

    The collision itself must be handled by the game model, using `solid`.
    """

    name = "wall"
    symbol = "W"
    solid = True

    def affect_car(self, car) -> None:
        """A car is never on a wall, so there is nothing to do."""


class Void(Terrain):
    """Void: sends the car back to its last checkpoint with zero speed.

    The area outside the map also counts as void.
    """

    name = "void"
    symbol = "."

    def affect_car(self, car) -> None:
        """Teleport the car back to its respawn point."""
        car.respawn()


ALL_TERRAINS = (Road, Grass, Dirt, Ice, Sand, Wall, Void)
