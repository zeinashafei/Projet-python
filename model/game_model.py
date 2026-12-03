from constants import GameState
from model.car import Car
from model.circuit import Circuit
from model.circuit_loader import CIRCUITS_DIR, load_circuit

DEFAULT_CIRCUIT = CIRCUITS_DIR / "circuit1.txt"
CAR_COLORS = ((255, 60, 0), (0, 120, 255))


def car_angle(start_angle: int) -> int:
    """Turn a circuit start_angle into the angle used by Car.

    In the circuit file 0 means right and 90 means up (usual maths angles).
    The car moves along (sin a, cos a) with y going down the screen, so for
    the car 0 means down, 90 right and 180 up: it is the same turn shifted
    by 90 degrees.
    """
    return start_angle + 90


class GameModel:
    """Whole game state: current screen, circuit and cars."""

    def __init__(self):
        self.state: str = GameState.MENU
        self.circuit: Circuit | None = None
        self.cars: list[Car] = []

    @property
    def car(self) -> Car:
        """Car of player 1."""
        return self.cars[0]

    @property
    def car2(self) -> Car:
        """Car of player 2."""
        return self.cars[1]

    def load_circuit(self, path=DEFAULT_CIRCUIT) -> None:
        """Load a circuit file and place the cars on their start cells."""
        self.circuit = load_circuit(path)
        self.spawn_cars()

    def spawn_cars(self) -> None:
        """Create one car per player on the start cells of the circuit."""
        self.cars = []
        for player_index, color in enumerate(CAR_COLORS):
            col, row = self.circuit.start_cell(player_index)
            car = Car(col, row, color=color)
            car.angle = car_angle(self.circuit.start_angle)
            car.set_respawn_point(car.x, car.y, car.angle)
            self.cars.append(car)

    def update(self) -> None:
        """
        pour Zeina
        on deplace chaque voiture par frame."""
        if self.state != GameState.RACING or self.circuit is None:
            return
        for car in self.cars:
            terrain = self.circuit.terrain_at(car.x, car.y) # quel terrain est sous la voiture
            car.update_position(terrain) # on le lui donne
