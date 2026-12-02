import pygame
import math
from constants import (
    CAR_ACCELERATION, CAR_WIDTH, CAR_HEIGHT, TILE_SIZE, FPS, EFFECT_BOOST
)

from model.terrain import Road, Terrain



class Car:

    def __init__(self, start_col: int, start_row: int, color = (255, 0, 0)):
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
  

    def accelerate(self) -> None:
        self.acceleration += CAR_ACCELERATION

    def brake_or_reverse(self) -> None:
        self.acceleration -= CAR_ACCELERATION

    def turn_left(self) -> None:
        if self.speed > 0:
            self.angle += 2
        elif self.speed < 0:
            self.angle -= 2

    def turn_right(self) -> None:
        if self.speed > 0:
            self.angle -= 2
        elif self.speed < 0:
            self.angle += 2

    def set_respawn_point(self, x, y, angle) -> None:
        self.respawn_point = (x, y, angle)

    def respawn(self) -> None:
        self.x, self.y, self.angle = self.respawn_point
        self.vx = 0.0
        self.vy = 0.0
        self.speed = 0.0
        self.acceleration = 0.0
        self.drifting = False
        self.boost_timer = 0

    def add_effect(self, name, duration) -> None:
        """Apply an effect to the car for a certain duration."""

        if name == EFFECT_BOOST:
            # Convert the boost duration from seconds to frames.
            self.boost_timer = duration * FPS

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

        # Friction with the Air
        self.vx *= 0.997
        self.vy *= 0.997

        self.x += self.vx
        self.y += self.vy

        # Measure signed speed along the car's nose so steering can account for reverse.
        self.speed = (self.vx * face_angle_x) + (self.vy * face_angle_y)

        # Clear the pedal input so it is read again on the next frame.
        self.acceleration = 0.0



    def build_sprite(self) -> pygame.Surface:
        surf = pygame.Surface((CAR_WIDTH, CAR_HEIGHT), pygame.SRCALPHA)
        pygame.draw.rect(surf, self.color, (0, 0, CAR_WIDTH,
                         CAR_HEIGHT), border_radius=5)
        return surf

    def get_rotated_sprite(self) -> tuple[pygame.Surface, pygame.Rect]:
        """Return the rotated sprite and center it on the car's position."""

        rotated = pygame.transform.rotate(self.sprite, self.angle)
        rect = rotated.get_rect(center=(int(self.x), int(self.y)))
        return rotated, rect
