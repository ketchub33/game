# src/game.py
import pygame
import sys
from src.config import SCREEN_WIDTH, SCREEN_HEIGHT, FPS, COLOR_BG
from src.states.gameplay_state import GameplayState

class Game:
    def __init__(self):
        # Инициализация всех модулей Pygame
        pygame.init()
        
        # Настройка экрана
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption("My Pygame JRPG")
        
        # Часы для ограничения FPS и расчета delta time
        self.clock = pygame.time.Clock()
        self.running = True
        
        # Паттерн "Состояние" (State Machine)
        # Позже здесь можно будет переключаться между MenuState и GameplayState
        self.state = GameplayState()

    def handle_events(self):
        events = pygame.event.get()
        for event in events:
            if event.type == pygame.QUIT:
                self.running = False
        
        # Состояние может вернуть новое состояние
        next_state = self.state.handle_events(events)
        if next_state is not None:
            self.state = next_state

    def update(self, dt):
        next_state = self.state.update(dt)
        if next_state is not None:
            self.state = next_state

    def draw(self):
        # Очистка экрана базовым цветом
        self.screen.fill(COLOR_BG)
        
        # Отрисовка текущего состояния поверх очищенного экрана
        self.state.draw(self.screen)
        
        # Обновление дисплея
        pygame.display.flip()

    def run(self):
        # Основной игровой цикл
        while self.running:
            # clock.tick(FPS) ждет нужного времени для поддержания FPS
            # Делим на 1000.0, чтобы получить dt в секундах (полезно для независимого от FPS движения)
            dt = self.clock.tick(FPS) / 1000.0
            
            self.handle_events()
            self.update(dt)
            self.draw()
            
        pygame.quit()
        sys.exit()