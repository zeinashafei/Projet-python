import math
import random
from abc import ABC, abstractmethod

from constants import EFFECT_BOOST
from model.hazard import BananaPeel, FallingBomb, PlantedBomb


class Rarity:
    """Item categories, from the most frequent to the rarest."""

    COMMON = "commun"
    RARE = "rare"
    EPIC = "épique"
    LEGENDARY = "légendaire"


# Chance (out of 100) that an item box picks each category.
RARITY_WEIGHTS = {
    Rarity.COMMON: 60,
    Rarity.RARE: 25,
    Rarity.EPIC: 12,
    Rarity.LEGENDARY: 3,
}

MUSHROOM_BOOST_DURATION = 1.5
STAR_DURATION = 10
# How far behind the car (pixels) a banana or a bomb is dropped, so that
# the car does not drive over its own trap.
DROP_DISTANCE = 45


def point_behind(car, distance: float) -> tuple[float, float]:
    """Pixel position `distance` pixels behind the car.

    The car moves along (sin angle, cos angle), so behind it is the
    opposite direction.
    """
    angle = math.radians(car.angle)
    return (car.x - math.sin(angle) * distance,
            car.y - math.cos(angle) * distance)


class Item(ABC):
    """An item a player holds until they use it.

    Every item has a name (shown in the HUD) and a rarity (used by
    ItemFactory). use() receives the player and the world, like the blocks:
    the world gives access to the opponent and to the hazards on the track.
    """

    name: str = "objet"
    rarity: str = Rarity.COMMON

    @abstractmethod
    def use(self, player, world) -> None:
        """Apply the item's effect for `player`."""


class Mushroom(Item):
    """Champignon: an immediate speed boost."""

    name = "Champignon"
    rarity = Rarity.COMMON

    def use(self, player, world) -> None:
        player.car.add_effect(EFFECT_BOOST, MUSHROOM_BOOST_DURATION)


class Banana(Item):
    """Banane: drops a peel behind the car; the next car on it slows down."""

    name = "Banane"
    rarity = Rarity.COMMON

    def use(self, player, world) -> None:
        world.add_hazard(BananaPeel(*point_behind(player.car, DROP_DISTANCE)))


class Bomb(Item):
    """Bombe: dropped on the track, explodes after a short delay."""

    name = "Bombe"
    rarity = Rarity.RARE

    def use(self, player, world) -> None:
        world.add_hazard(PlantedBomb(*point_behind(player.car, DROP_DISTANCE)))


class Star(Item):
    """Étoile: the car is invulnerable for STAR_DURATION seconds."""

    name = "Étoile"
    rarity = Rarity.EPIC

    def use(self, player, world) -> None:
        # Needs the invulnerability effect in Car (Zeina).
        pass


class BlueShell(Item):
    """Carapace bleue: a bomb falls right on the opponent."""

    name = "Carapace bleue"
    rarity = Rarity.LEGENDARY

    def use(self, player, world) -> None:
        target = world.opponent_of(player).car
        world.add_hazard(FallingBomb(target.x, target.y))


ALL_ITEMS = (Mushroom, Banana, Bomb, Star, BlueShell)


class ItemFactory:
    """Creates the random item given by an item box.

    Two draws: first a rarity, using RARITY_WEIGHTS (common items are much
    more likely than legendary ones), then one item of that rarity, all
    items of a rarity being equally likely.
    """

    def __init__(self, rng: random.Random | None = None):
        # A random generator can be given so that tests get the same draws.
        self.rng = rng or random.Random()
        self.items_by_rarity = {rarity: [] for rarity in RARITY_WEIGHTS}
        for item_class in ALL_ITEMS:
            self.items_by_rarity[item_class.rarity].append(item_class)

    def random_rarity(self) -> str:
        """Pick a rarity, the more common ones more often."""
        rarities = list(RARITY_WEIGHTS)
        weights = list(RARITY_WEIGHTS.values())
        return self.rng.choices(rarities, weights=weights)[0]

    def random_item(self) -> Item:
        """Return a new random item."""
        item_class = self.rng.choice(self.items_by_rarity[self.random_rarity()])
        return item_class()
