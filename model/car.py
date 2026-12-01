import pygame
import math
from constants import (
    CAR_ACCELERATION, CAR_WIDTH, CAR_HEIGHT, TILE_SIZE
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
  

    def accelerate(self) -> None:
        self.acceleration += CAR_ACCELERATION

    def brake_or_reverse(self) -> None:
        self.acceleration -= CAR_ACCELERATION

    def turn_left(self) -> None:
        if self.speed > 0:
            self.angle += 3
        elif self.speed < 0:
            self.angle -= 3

    def turn_right(self) -> None:
        if self.speed > 0:
            self.angle -= 3
        elif self.speed < 0:
            self.angle += 3

    def update_position(self) -> None:
        angle_rad = math.radians(self.angle)

        face_angle_x = math.sin(angle_rad)
        face_angle_y = math.cos(angle_rad)

        self.vx += self.acceleration * face_angle_x
        self.vy += self.acceleration * face_angle_y 

        right_x = -face_angle_y
        right_y = face_angle_x
        sideways_speed = self.vx * right_x + self.vy * right_y

        grip = 0.10

        self.vx -= grip * sideways_speed * right_x
        self.vy -= grip * sideways_speed * right_y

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
