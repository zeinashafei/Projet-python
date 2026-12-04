import pygame
import math
from constants import (

    CAR_ACCELERATION, CAR_WIDTH, CAR_HEIGHT, TILE_SIZE, LOCK_BRAKES, LOCK_ENGINE, LOCK_INVERTED, LOCK_STEERING, EFFECT_BOOST, FPS

)





class Car:
    """Represents a player's car in the game."""

    def __init__(self, start_col: int, start_row: int, color = (255, 0, 0)):
        """Initialize the car's position, speed, angle, and other attributes."""
        self.x = start_col * TILE_SIZE + TILE_SIZE // 2
        self.y = start_row * TILE_SIZE + TILE_SIZE // 2
        self.speed: float = 0.0
        self.angle: float = 180.0
        self.color = color
        self.sprite = self.build_sprite() 
        self.vx = 0.0
        self.vy = 0.0
        self.acceleration = 0.0
        self.drifting = False
        self.boost_timer = 0
        self.respawn_point = (self.x, self.y, self.angle)
        self.locks = set()

  

    def add_lock(self, lock) -> None:
        """Add a lock to the car, preventing certain actions."""

        self.locks.add(lock)

    def clear_locks(self) -> None:
        """Remove all locks from the car, allowing all actions."""

        self.locks.clear()



    def accelerate(self) -> None:
        """Increase the car's acceleration if not locked."""

        if LOCK_ENGINE not in self.locks:
            self.acceleration += CAR_ACCELERATION



    def brake_or_reverse(self) -> None:
        """Decrease the car's acceleration if not locked."""

        if LOCK_BRAKES not in self.locks:
            self.acceleration -= CAR_ACCELERATION



    def turn_left(self) -> None:
        self.steer(2)

    def turn_right(self) -> None:
        self.steer(-2)

    def steer(self, angle_change) -> None:
        """Change the car's angle based on the input, while respecting locks."""

        if LOCK_STEERING in self.locks:
            return 
        if LOCK_INVERTED in self.locks:
            angle_change = -angle_change

        if self.speed > 0: 
            self.angle += angle_change

        # Reverse the steering direction when the car is moving backwards.
        elif self.speed < 0:
            self.angle -= angle_change



    def set_respawn_point(self, x, y, angle) -> None:
        """Save the position and angle to restore on respawn."""

        self.respawn_point = (x, y, angle)

    def respawn(self) -> None:
        """Reset the car's position to the respawn point and stop the car."""

        self.x, self.y, self.angle = self.respawn_point
        self.vx = 0.0
        self.vy = 0.0
        self.speed = 0.0
        self.acceleration = 0.0
        self.drifting = False
        self.boost_timer = 0
        self.clear_locks()



    def add_effect(self, name, duration) -> None:
        """Apply an effect to the car for a certain duration."""

        if name == EFFECT_BOOST:
            # Convert the boost duration from seconds to frames.
            self.boost_timer = duration * FPS



    def hit_by_banana(self) -> None:
        """Handle the car being hit by a banana/ speed divided by 2."""
        self.vx /= 2
        self.vy /= 2
        self.speed /= 2



    def hit_by_bomb(self) -> None:
        """Handle the car being hit by a bomb/ stops car."""
        self.vx = 0
        self.vy = 0
        self.speed = 0
        self.acceleration = 0
        self.drifting = False
        self.boost_timer = 0



    def apply_traction(self, terrain, face_angle_x, face_angle_y) -> None:
        """Apply traction to the car based on the terrain's properties.Update acceleration and velocity accordingly."""

        real_acceleration = self.acceleration * terrain.traction

        if self.boost_timer > 0:
            if self.acceleration >=0 :
                real_acceleration += CAR_ACCELERATION
            self.boost_timer -= 1

        self.vx += real_acceleration * face_angle_x
        self.vy += real_acceleration * face_angle_y



    def apply_grip(self, terrain, face_angle_x, face_angle_y) -> None:
        """Apply grip to the car based on the terrain's properties. 
           Use the grip value to detect drifting and reduce sliding."""

        # Rotate the facing direction by 90 degrees to find the car's right side.
        right_x = -face_angle_y
        right_y = face_angle_x

        # Project the velocity onto the car's right side to measure sideways slip.
        sideways_speed = self.vx * right_x + self.vy * right_y

        # Use the magnitude so sliding left and sliding right have the same threshold.
        self.drifting = abs(sideways_speed) > terrain.grip


        if self.drifting:
            sideways_correction = terrain.drift_friction * sideways_speed
        else:
            sideways_correction = sideways_speed

        self.vx -= sideways_correction * right_x
        self.vy -= sideways_correction * right_y



    def update_position(self, terrain) -> None:
        """Update the car's position and velocity for one frame."""

        angle_rad = math.radians(self.angle)
        face_angle_x = math.sin(angle_rad)
        face_angle_y = math.cos(angle_rad)

        self.apply_traction(terrain, face_angle_x, face_angle_y)
        self.apply_grip(terrain, face_angle_x, face_angle_y)

        # Air friction, plus the rolling resistance of soft ground (sand).
        friction = 0.997 * (1 - terrain.rolling_resistance)
        self.vx *= friction
        self.vy *= friction

        self.x += self.vx
        self.y += self.vy

        # Measure signed speed along the car's nose so steering can account for reverse.
        self.speed = (self.vx * face_angle_x) + (self.vy * face_angle_y)

        # Clear the pedal input so it is read again on the next frame.
        self.acceleration = 0.0



    def build_sprite(self) -> pygame.Surface:
        """Draw the car sprite in the player's color."""

        surf = pygame.Surface((CAR_WIDTH, CAR_HEIGHT), pygame.SRCALPHA)
        pygame.draw.rect(surf, self.color, (0, 0, CAR_WIDTH,
                         CAR_HEIGHT), border_radius=5)
        return surf



    def get_rotated_sprite(self) -> tuple[pygame.Surface, pygame.Rect]:
        """Return the rotated sprite and center it on the car's position."""

        rotated = pygame.transform.rotate(self.sprite, self.angle)
        rect = rotated.get_rect(center=(int(self.x), int(self.y)))
        return rotated, rect
