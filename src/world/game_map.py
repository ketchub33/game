# src/world/game_map.py
import json
import pygame
from src.config import TILE_SIZE, COLOR_GRASS, COLOR_WALL

class GameMap:
    def __init__(self, filepath):
        self.load_from_file(filepath)

    def load_from_file(self, filepath):
        with open(filepath, 'r', encoding='utf-8') as f:
            data = json.load(f)
            
        self.name = data.get("name", "Unknown Level")
        self.grid = data["grid"]
        self.start_x = data["start_x"]
        self.start_y = data["start_y"]
        self.next_level = data.get("next_level") # Путь к следующей карте
        
        self.width = len(self.grid[0])
        self.height = len(self.grid)

    def is_wall(self, x, y):
        # Защита от выхода за границы
        if 0 <= x < self.width and 0 <= y < self.height:
            return self.grid[y][x] == 1
        return True # За границами карты всегда "стена"

    def get_tile(self, x, y):
        if 0 <= x < self.width and 0 <= y < self.height:
            return self.grid[y][x]
        return None

    def draw(self, surface):
        for row_idx in range(self.height):
            for col_idx in range(self.width):
                tile = self.grid[row_idx][col_idx]
                rect = pygame.Rect(col_idx * TILE_SIZE, row_idx * TILE_SIZE, TILE_SIZE, TILE_SIZE)
                
                if tile == 1:
                    pygame.draw.rect(surface, COLOR_WALL, rect)
                elif tile == 0:
                    pygame.draw.rect(surface, COLOR_GRASS, rect)
                elif tile == 2:
                    # Рисуем "лестницу" или "дверь" (например, синим)
                    pygame.draw.rect(surface, (50, 100, 200), rect)