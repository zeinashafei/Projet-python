from constants import GameState
from model.car import Car
from model.circuit import Circuit
from model.circuit_loader import CIRCUITS_DIR, load_circuit

DEFAULT_CIRCUIT = CIRCUITS_DIR / "test.txt"
CAR_COLORS = ((255, 60, 0), (0, 120, 255))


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
            self.cars.append(Car(col, row, color=color))

    def update(self) -> None:
        """
        pour Zeina
        on deplace chaque voiture par frame."""
        if self.state != GameState.RACING or self.circuit is None:
            return
        for car in self.cars:
            terrain = self.circuit.terrain_at(car.x, car.y) # quel terrain est sous la voiture
            car.update_position(terrain) # on le lui donne
