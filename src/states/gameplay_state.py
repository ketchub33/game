# src/states/gameplay_state.py
import pygame
from src.entities.player import Player
from src.entities.enemy import Enemy # <--- Импортируем врага
from src.world.game_map import GameMap
from src.states.combat_state import CombatState # <--- Импортируем сцену боя

class GameplayState:
    def __init__(self):
        self.load_level("data/maps/level_1.json")
        
        # Для теста создадим одного врага вручную (например, на координатах 5, 5)
        self.enemies = [Enemy(3, 5)]

    def load_level(self, filepath):
        self.current_map = GameMap(filepath)
        self.player = Player(self.current_map.start_x, self.current_map.start_y)

    def handle_events(self, events):
        for event in events:
            if event.type == pygame.KEYDOWN:
                dx, dy = 0, 0
                if event.key in (pygame.K_LEFT, pygame.K_a): dx = -1
                elif event.key in (pygame.K_RIGHT, pygame.K_d): dx = 1
                elif event.key in (pygame.K_UP, pygame.K_w): dy = -1
                elif event.key in (pygame.K_DOWN, pygame.K_s): dy = 1
                
                if dx != 0 or dy != 0:
                    self.player.move(dx, dy, self.current_map)
        return self

    def update(self, dt):
        self.player.update(dt)
        for enemy in self.enemies:
            enemy.update(dt)

        # ПРОВЕРКА НА БОЙ: Если игрок остановился и стоит на одной клетке с врагом
        if not self.player.is_moving:
            for enemy in self.enemies:
                if self.player.grid_x == enemy.grid_x and self.player.grid_y == enemy.grid_y:
                    # Возвращаем новую сцену боя, передаем туда себя (self) и врага
                    return CombatState(self, enemy)
                    
        return self # Если ничего не произошло, продолжаем бегать по карте

    def draw(self, surface):
        self.current_map.draw(surface)
        self.player.draw(surface)
        # Рисуем всех живых врагов
        for enemy in self.enemies:
            enemy.draw(surface)