# src/states/combat_state.py
import pygame
from src.config import SCREEN_WIDTH, SCREEN_HEIGHT

class CombatState:
    def __init__(self, previous_state, enemy):
        self.previous_state = previous_state
        self.enemy = enemy
        # Инициализируем стандартный шрифт Pygame для текста
        self.font = pygame.font.SysFont(None, 48)

    def handle_events(self, events):
        for event in events:
            if event.type == pygame.KEYDOWN:
                # Нажали ПРОБЕЛ - имитируем победу
                if event.key == pygame.K_SPACE:
                    # Удаляем убитого врага из списка на карте
                    if self.enemy in self.previous_state.enemies:
                        self.previous_state.enemies.remove(self.enemy)
                    # Возвращаем карту (переключаем состояние обратно)
                    return self.previous_state
                
                # Нажали ESC - сбегаем (враг остается живым)
                elif event.key == pygame.K_ESCAPE:
                    # Просто возвращаемся на карту
                    return self.previous_state
        return self # Остаемся в бою

    def update(self, dt):
        return self

    def draw(self, surface):
        # Заливаем экран черным цветом (сцена боя)
        surface.fill((20, 20, 20))
        
        # Рисуем текст
        text = self.font.render(f"Бой! Вы встретили: {self.enemy.name}", True, (255, 255, 255))
        hint = self.font.render("ПРОБЕЛ - Победить, ESC - Сбежать", True, (150, 150, 150))
        
        surface.blit(text, (50, SCREEN_HEIGHT // 3))
        surface.blit(hint, (50, SCREEN_HEIGHT // 2))