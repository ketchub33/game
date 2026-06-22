# src/game.py
import pygame
import sys
from src.config import SCREEN_WIDTH, SCREEN_HEIGHT, FPS, COLOR_BG
from src.states.menu_state import MenuState


class Game:
    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption("ЭДЕМ: ГЛАВА 1")
        self.clock = pygame.time.Clock()
        self.running = True
        self.state = MenuState(self, mode="main")

    def handle_events(self):
        events = pygame.event.get()
        for event in events:
            if event.type == pygame.QUIT:
                self.running = False

        self.state = self.state.handle_events(events)

    def update(self, dt):
        self.state = self.state.update(dt)

    def draw(self):
        self.screen.fill(COLOR_BG)
        self.state.draw(self.screen)
        pygame.display.flip()

    def run(self):
        while self.running:
            dt = self.clock.tick(FPS) / 1000.0
            self.handle_events()
            self.update(dt)
            self.draw()

        pygame.quit()
        sys.exit()
