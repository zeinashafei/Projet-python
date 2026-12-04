from abc import ABC, abstractmethod

from constants import (
    TILE_SIZE,
    BOOST_BLOCK_DURATION,
    EFFECT_BOOST,
    LOCK_STEERING,
    LOCK_BRAKES,
    LOCK_ENGINE,
    LOCK_INVERTED,
)


class Block(ABC):
    """Base class for the elements a tile can hold on top of its terrain.

    A block reacts when a car enters its tile, through on_enter().
    `world` is the GameModel, which gives access to the race, the item
    factory and the other players.
    """

    name: str = "block"
    symbol: str = ""

    def __init__(self, col: int, row: int):
        self.col = col
        self.row = row

    def center(self) -> tuple[float, float]:
        """Pixel position of the centre of the block's tile."""
        return ((self.col + 0.5) * TILE_SIZE, (self.row + 0.5) * TILE_SIZE)

    @abstractmethod
    def on_enter(self, player, world) -> None:
        """React to `player`'s car entering this tile."""


class StartBlock(Block):
    """Starting position of one player (marked '1' or '2' in circuit files)."""

    name = "start"

    def __init__(self, col: int, row: int, player_index: int):
        super().__init__(col, row)
        self.player_index = player_index

    def on_enter(self, player, world) -> None:
        """Driving over a start block does nothing."""


class Checkpoint(Block):
    """Checkpoint: must be passed before the finish line counts a lap.

    Touching checkpoint tiles form a single gate, identified by `gate_id`
    (set by the circuit loader). Passing a checkpoint also becomes the
    respawn point and removes the locks of special blocks.
    """

    name = "checkpoint"
    symbol = "C"

    def __init__(self, col: int, row: int):
        super().__init__(col, row)
        self.gate_id = -1

    def on_enter(self, player, world) -> None:
        """Record the gate, remove the locks, and become the respawn point."""
        world.race.pass_checkpoint(player, self.gate_id)
        player.car.clear_locks()
        player.car.set_respawn_point(*self.center(), player.car.angle)


class FinishLine(Block):
    """Finish line: adds a lap once every checkpoint has been passed."""

    name = "finish"
    symbol = "F"

    def on_enter(self, player, world) -> None:
        """Ask the race to count a lap, and become the respawn point."""
        world.race.cross_finish_line(player)
        player.car.set_respawn_point(*self.center(), player.car.angle)


class Boost(Block):
    """Boost pad: gives a short burst of acceleration."""

    name = "boost"
    symbol = "B"

    def on_enter(self, player, world) -> None:
        """Start the boost effect on the car (needs Car.add_effect)."""
        player.car.add_effect(EFFECT_BOOST, BOOST_BLOCK_DURATION)


class ItemBox(Block):
    """Item box: gives a random item to a player who has none."""

    name = "item_box"
    symbol = "?"

    def on_enter(self, player, world) -> None:
        """Give an item, unless the player already holds one."""
        if player.item is None:
            player.item = world.item_factory.random_item()


class LockBlock(Block):
    """Special block that disables part of the controls until the car
    reaches a checkpoint or a reset block. Subclasses choose the `lock`."""

    lock: str = ""

    def on_enter(self, player, world) -> None:
        """Put this block's lock on the car."""
        player.car.add_lock(self.lock)


class SteeringLockBlock(LockBlock):
    """The car can no longer turn."""

    name = "steering_lock"
    symbol = "L"
    lock = LOCK_STEERING


class BrakeLockBlock(LockBlock):
    """The car can no longer brake or reverse."""

    name = "brake_lock"
    symbol = "K"
    lock = LOCK_BRAKES


class EngineCutBlock(LockBlock):
    """The car can no longer accelerate."""

    name = "engine_cut"
    symbol = "E"
    lock = LOCK_ENGINE


class InvertedSteeringBlock(LockBlock):
    """Left and right are swapped (extra special block)."""

    name = "inverted_steering"
    symbol = "V"
    lock = LOCK_INVERTED


class ResetBlock(Block):
    """Removes every lock put by special blocks."""

    name = "reset"
    symbol = "X"

    def on_enter(self, player, world) -> None:
        """Remove every lock from the car."""
        player.car.clear_locks()


# Blocks that can be built from their symbol and position alone.
SIMPLE_BLOCKS = (Checkpoint, FinishLine, Boost, ItemBox, SteeringLockBlock,
                 BrakeLockBlock, EngineCutBlock, InvertedSteeringBlock,
                 ResetBlock)
