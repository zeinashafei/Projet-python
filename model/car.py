import pygame
import math
from constants import (
    CAR_ACCELERATION, CAR_WIDTH, CAR_HEIGHT, TILE_SIZE, LOCK_BRAKES, LOCK_ENGINE, LOCK_INVERTED, LOCK_STEERING, EFFECT_BOOST
)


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
        self.locks = set()
  

    def add_lock(self, lock) -> None:
        self.locks.add(lock)


    def clear_locks(self) -> None:
        self.locks.clear()


    def accelerate(self) -> None:
        if LOCK_ENGINE not in self.locks:
            self.acceleration += CAR_ACCELERATION

    def brake_or_reverse(self) -> None:
        if LOCK_BRAKES not in self.locks:
            self.acceleration -= CAR_ACCELERATION

    def turn_left(self) -> None:
        self.steer(2)

    def turn_right(self) -> None:
        self.steer(-2)

    def steer(self, angle_change) -> None:
        if LOCK_STEERING in self.locks:
            return 
        if LOCK_INVERTED in self.locks:
            angle_change = -angle_change

        if self.speed > 0: 
            self.angle += angle_change
        elif self.speed < 0:
            self.angle -= angle_change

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
        self.clear_locks()


    def update_position(self) -> None:
        angle_rad = math.radians(self.angle)

        face_angle_x = math.sin(angle_rad)
        face_angle_y = math.cos(angle_rad)

        self.vx += self.acceleration * face_angle_x
        self.vy += self.acceleration * face_angle_y 

        right_x = -face_angle_y
        right_y = face_angle_x
        sideways_speed = self.vx * right_x + self.vy * right_y

        drift_friction = 0.08
        grip = 0.15

        self.drifting = abs(sideways_speed) > grip

        if self.drifting:
            sideways_correction = drift_friction * sideways_speed
        else:
            sideways_correction = sideways_speed

        self.vx -= sideways_correction * right_x
        self.vy -= sideways_correction * right_y

        self.vx *= 0.995
        self.vy *= 0.995

        self.x += self.vx
        self.y += self.vy

        self.speed = (self.vx * face_angle_x) + (self.vy * face_angle_y)
        self.acceleration = 0.0



    def build_sprite(self) -> pygame.Surface:
        surf = pygame.Surface((CAR_WIDTH, CAR_HEIGHT), pygame.SRCALPHA)
        pygame.draw.rect(surf, self.color, (0, 0, CAR_WIDTH,
                         CAR_HEIGHT), border_radius=5)
        return surf

    def get_rotated_sprite(self) -> tuple[pygame.Surface, pygame.Rect]:
        rotated = pygame.transform.rotate(self.sprite, self.angle)
        rect = rotated.get_rect(center=(int(self.x), int(self.y)))
        return rotated, rect
