from constants import CAR_WIDTH, GameState
from model.car import Car
from model.circuit import Circuit
from model.circuit_loader import CIRCUITS_DIR, load_circuit
from model.hazard import Hazard
from model.item import ItemFactory
from model.player import Player
from model.race_manager import RaceManager

DEFAULT_CIRCUIT = CIRCUITS_DIR / "circuit1.txt"
CAR_COLORS = ((255, 60, 0), (0, 120, 255))
# Half the size of the square used to test if a car touches a wall.
CAR_HIT_RADIUS = CAR_WIDTH // 2
# Share of the speed kept (and reversed) when a car bounces off a wall.
WALL_BOUNCE = 0.5


def car_angle(start_angle: int) -> int:
    """Turn a circuit start_angle into the angle used by Car.

    In the circuit file 0 means right and 90 means up (usual maths angles).
    The car moves along (sin a, cos a) with y going down the screen, so for
    the car 0 means down, 90 right and 180 up: it is the same turn shifted
    by 90 degrees.
    """
    return start_angle + 90


class GameModel:
    """Whole game state: current screen, circuit, cars, players and race.

    It is also the "world" given to the blocks: a block reaches the race
    rules through world.race.
    """

    def __init__(self):
        self.state: str = GameState.MENU
        self.circuit: Circuit | None = None
        self.cars: list[Car] = []
        self.players: list[Player] = []
        self.race: RaceManager | None = None
        # Used by the item boxes through world.item_factory.
        self.item_factory = ItemFactory()
        self.hazards: list[Hazard] = []
        self.circuit_paths = sorted(CIRCUITS_DIR.glob("circuit*.txt"))
        self.circuit_index = 0
        self.circuit_previews = [load_circuit(path) for path in self.circuit_paths]
        self.circuit_names = [circuit.name for circuit in self.circuit_previews]
        # Pause menu: 0 = REPRENDRE, 1 = MENU PRINCIPAL
        self.pause_index = 0

    @property
    def car(self) -> Car:
        """Car of player 1."""
        return self.cars[0]

    @property
    def car2(self) -> Car:
        """Car of player 2."""
        return self.cars[1]

    @property
    def selected_circuit_path(self):
        """Path of the circuit currently selected in the menu."""
        return self.circuit_paths[self.circuit_index]

    def change_circuit(self, step: int) -> None:
        self.circuit_index = (self.circuit_index + step) % len(self.circuit_paths)

    def load_circuit(self, path=DEFAULT_CIRCUIT) -> None:
        """Load a circuit file and get a race ready on it."""
        self.circuit = load_circuit(path)
        self.start_race()

    def start_race(self) -> None:
        """Start a new race on the current circuit.

        Fresh cars on the start cells, one Player per car, and a RaceManager
        that knows the number of laps and gates of this circuit. The race
        begins with its countdown.
        """
        self.spawn_cars()
        self.players = [Player(index, car) for index, car in enumerate(self.cars)]
        self.race = RaceManager(self.players, self.circuit.laps,
                                self.circuit.gate_count)
        self.hazards = []

    def opponent_of(self, player: Player) -> Player:
        """The other player (used by the blue shell)."""
        return self.players[1 - player.index]

    def use_item(self, player_index: int) -> None:
        """Use the item held by a player, if any, during the race.

        The item works on its own through use(player, world); then the
        player holds nothing and can take a new item from a '?' box.
        """
        player = self.players[player_index]
        if player.item is None or not self.race.is_running or player.finished:
            return
        player.item.use(player, self)
        player.item = None

    def respawn_player(self, player_index: int) -> None:
        """Send a player back to their last checkpoint (respawn key)."""
        if self.race.is_running:
            self.players[player_index].car.respawn()

    def add_hazard(self, hazard: Hazard) -> None:
        """Put a hazard on the track (used by the items)."""
        self.hazards.append(hazard)

    def update_hazards(self) -> None:
        """Let every hazard react, then remove the ones that are gone."""
        for hazard in self.hazards:
            hazard.update(self)
        self.hazards = [hazard for hazard in self.hazards if hazard.alive]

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
        """Move every car by one frame, then let the walls, the terrain,
        the blocks and the hazards react."""
        if self.state != GameState.RACING or self.race is None:
            return
        self.race.update()
        for player in self.players:
            car = player.car
            if not self.race.is_running:
                # Countdown (or race over): the car stays still, and the
                # pedal pressed meanwhile is forgotten so it does not pile up.
                car.acceleration = 0.0
                continue
            if player.star_timer > 0:
                player.star_timer -= 1
            terrain = self.circuit.terrain_at(car.x, car.y) # quel terrain est sous la voiture
            old_x, old_y = car.x, car.y
            car.update_position(terrain) # on le lui donne
            self.resolve_walls(car, old_x, old_y)
            # Special effect of the ground the car has just moved onto
            # (the void sends it back to its last checkpoint).
            self.circuit.terrain_at(car.x, car.y).affect_car(car)
            self.check_new_cell(player)
        if self.race.is_running:
            self.update_hazards()

    def check_new_cell(self, player: Player) -> None:
        """Trigger the block of the tile the car has just entered.

        A block reacts once, when the car enters its tile, not at every
        frame the car stays on it: we compare with the cell of the previous
        frame, kept in player.last_cell.
        """
        tile = self.circuit.get_tile_at_pixel(player.car.x, player.car.y)
        cell = (tile.col, tile.row) if tile is not None else None
        if cell == player.last_cell:
            return
        player.last_cell = cell
        if tile is not None and tile.block is not None:
            tile.block.on_enter(player, self)

    def is_blocked(self, x: float, y: float) -> bool:
        """True if a car centred on (x, y) would touch a wall.

        We test the four corners of a square around the centre, so the car
        stops at its edge and not only when its middle reaches the wall.
        """
        r = CAR_HIT_RADIUS
        for corner_x, corner_y in ((x - r, y - r), (x + r, y - r),
                                   (x - r, y + r), (x + r, y + r)):
            if self.circuit.terrain_at(corner_x, corner_y).solid:
                return True
        return False

    def resolve_walls(self, car: Car, old_x: float, old_y: float) -> None:
        """Undo the part of the last move that went into a wall, with a bounce.

        One axis at a time: first keep the horizontal move only if it is
        free, then the vertical one. A car hitting a wall at an angle so
        loses only the speed going into the wall and slides along it,
        instead of sticking to it.
        """
        new_x, new_y = car.x, car.y
        if not self.is_blocked(new_x, new_y):
            return
        if self.is_blocked(new_x, old_y):
            new_x = old_x
            car.vx = -car.vx * WALL_BOUNCE
        if self.is_blocked(new_x, new_y):
            new_y = old_y
            car.vy = -car.vy * WALL_BOUNCE
        car.x, car.y = new_x, new_y
