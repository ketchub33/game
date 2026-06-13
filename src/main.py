import pygame
import sys

# 1. Инициализация pygame
pygame.init()

# 2. Установка размеров окна
width, height = 800, 600
screen = pygame.display.set_mode((width, height))
pygame.display.set_caption("Мое окно Pygame")

# 3. Основной цикл программы
while True:
    # Обработка событий (например, нажатие на крестик)
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            sys.exit()

    # Обновление экрана
    pygame.display.flip()