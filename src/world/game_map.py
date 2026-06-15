# src/world/game_map.py
import json
import pygame
import math
from src.config import TILE_SIZE, COLOR_ESSENCE
from src.utils.resource_manager import ResourceManager

class GameMap:
    # Именованные константы для исключения "магических чисел" (Magic Numbers)
    TILE_FLOOR = 0
    TILE_WALL = 1
    TILE_TRANSITION = 2  # Явное обозначение тайла перехода на новую локацию
    TILE_ESSENCE = 3     # Источник багровой эссенции (для "пробирки" / трипа)

    def __init__(self, filepath):
        self.load_from_file(filepath)

    def load_from_file(self, filepath):
        with open(filepath, 'r', encoding='utf-8') as f:
            data = json.load(f)

        self.name = data.get("name", "Unknown Level")
        self.grid = data["grid"]
        self.start_x = data["start_x"]
        self.start_y = data["start_y"]
        self.next_level_base = data.get("next_level_base") or data.get("next_level")  # Базовое имя следующей локации

        self.width = len(self.grid[0]) if self.grid else 0
        self.height = len(self.grid)

    def is_wall(self, x, y):
        if 0 <= x < self.width and 0 <= y < self.height:
            return self.grid[y][x] == self.TILE_WALL
        return True

    def is_transition(self, x, y):
        """Проверяет, является ли координата точкой перехода на следующую локацию."""
        if 0 <= x < self.width and 0 <= y < self.height:
            return self.grid[y][x] == self.TILE_TRANSITION
        return False

    def get_tile(self, x, y):
        if 0 <= x < self.width and 0 <= y < self.height:
            return self.grid[y][x]
        return None

    def collect_essence(self, x, y):
        """
        Если на клетке (x, y) есть источник эссенции - "забирает" его
        (клетка становится обычным полом) и возвращает True.
        Иначе возвращает False.
        """
        if 0 <= x < self.width and 0 <= y < self.height:
            if self.grid[y][x] == self.TILE_ESSENCE:
                self.grid[y][x] = self.TILE_FLOOR
                return True
        return False

    def draw(self, surface):
        # Базовый размер тайла на самой картинке (в пикселях)
        ORIGINAL_TILE_SIZE = 32

        for row_idx in range(self.height):
            for col_idx in range(self.width):
                tile = self.grid[row_idx][col_idx]

                # Вычисляем координаты для отрисовки на экране
                x = col_idx * TILE_SIZE
                y = row_idx * TILE_SIZE

                if tile == self.TILE_WALL:
                    img = ResourceManager.get_sprite(
                        "assets/sprites/TX Tileset Wall.png",
                        x=0, y=ORIGINAL_TILE_SIZE,
                        width=ORIGINAL_TILE_SIZE, height=ORIGINAL_TILE_SIZE,
                        scale_size=(TILE_SIZE, TILE_SIZE)
                    )
                    surface.blit(img, (x, y))

                elif tile == self.TILE_FLOOR:
                    img = ResourceManager.get_sprite(
                        "assets/sprites/TX Tileset Stone Ground.png",
                        x=0, y=0,
                        width=ORIGINAL_TILE_SIZE, height=ORIGINAL_TILE_SIZE,
                        scale_size=(TILE_SIZE, TILE_SIZE)
                    )
                    surface.blit(img, (x, y))

                elif tile == self.TILE_TRANSITION:
                    # ВРЕМЕННО: Рисуем ярко-зеленый квадрат для отладки
                    # Это поможет понять, видит ли движок тайл перехода
                    pygame.draw.rect(surface, (0, 255, 0), (x, y, TILE_SIZE, TILE_SIZE))

                elif tile == self.TILE_ESSENCE:
                    # Сначала рисуем пол под источником эссенции
                    img = ResourceManager.get_sprite(
                        "assets/sprites/TX Tileset Stone Ground.png",
                        x=0, y=0,
                        width=ORIGINAL_TILE_SIZE, height=ORIGINAL_TILE_SIZE,
                        scale_size=(TILE_SIZE, TILE_SIZE)
                    )
                    surface.blit(img, (x, y))

                    # Затем пульсирующий багровый сгусток эссенции
                    center = (x + TILE_SIZE // 2, y + TILE_SIZE // 2)
                    pulse = abs(math.sin(pygame.time.get_ticks() / 300.0))
                    radius = int(TILE_SIZE * 0.18 + pulse * TILE_SIZE * 0.08)

                    glow = pygame.Surface((TILE_SIZE, TILE_SIZE), pygame.SRCALPHA)
                    pygame.draw.circle(glow, (*COLOR_ESSENCE, 90), (TILE_SIZE // 2, TILE_SIZE // 2), radius + 6)
                    surface.blit(glow, (x, y))

                    pygame.draw.circle(surface, COLOR_ESSENCE, center, radius)
                    pygame.draw.circle(surface, (255, 255, 255), center, radius, 1)
