# src/entities/entity.py
import pygame
from src.config import TILE_SIZE

class Entity:
    def __init__(self, grid_x, grid_y, color):
        self.grid_x = grid_x
        self.grid_y = grid_y
        self.color = color
        
        # Пиксельные координаты
        self.pix_x = grid_x * TILE_SIZE
        self.pix_y = grid_y * TILE_SIZE
        
        self.move_speed = 5
        self.is_moving = False

    def move(self, dx, dy, game_map):
        if self.is_moving:
            return

        next_x = self.grid_x + dx
        next_y = self.grid_y + dy

        # Используем метод карты для проверки коллизий
        if not game_map.is_wall(next_x, next_y):
            self.grid_x = next_x
            self.grid_y = next_y
            self.is_moving = True

    def update(self, dt):
        target_x = self.grid_x * TILE_SIZE
        target_y = self.grid_y * TILE_SIZE

        if self.pix_x < target_x: self.pix_x += self.move_speed
        elif self.pix_x > target_x: self.pix_x -= self.move_speed
        
        if self.pix_y < target_y: self.pix_y += self.move_speed
        elif self.pix_y > target_y: self.pix_y -= self.move_speed

        if self.pix_x == target_x and self.pix_y == target_y:
            self.is_moving = False

    def draw(self, surface):
        # Базовая отрисовка (можно переопределить в наследниках)
        rect = pygame.Rect(self.pix_x, self.pix_y, TILE_SIZE, TILE_SIZE)
        pygame.draw.circle(surface, self.color, rect.center, TILE_SIZE // 2 - 4)