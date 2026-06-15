# src/states/menu_state.py
import sys
import pygame
from src.config import SCREEN_WIDTH, SCREEN_HEIGHT, COLOR_BG, COLOR_UI_TEXT, COLOR_UI_GOLD


class MenuState:
    """
    Универсальное состояние меню.

    mode == "main"  -> главное меню при запуске игры
    mode == "pause" -> меню паузы (вызывается из GameplayState по Esc)
    mode == "gameover" -> экран "ГГ окончательно потерян" (на случай будущих расширений)
    """

    def __init__(self, game=None, mode="main", previous_state=None, message=None):
        self.game = game
        self.mode = mode
        self.previous_state = previous_state
        self.message = message

        pygame.font.init()
        self.title_font = pygame.font.SysFont("Courier New", 48, bold=True)
        self.font = pygame.font.SysFont("Courier New", 28, bold=True)
        self.hint_font = pygame.font.SysFont("Courier New", 18)

        self.selected = 0

        if mode == "main":
            self.title = "ЭДЕМ: ГЛАВА 1"
            self.options = ["Начать трип", "Выход"]
        elif mode == "pause":
            self.title = "ПАУЗА"
            self.options = ["Продолжить", "В главное меню", "Выход из игры"]
        else:  # gameover / прочее
            self.title = "РАССИНХРОН"
            self.options = ["В главное меню", "Выход из игры"]

    def handle_events(self, events):
        for event in events:
            if event.type == pygame.KEYDOWN:
                if event.key in (pygame.K_UP, pygame.K_w):
                    self.selected = (self.selected - 1) % len(self.options)
                elif event.key in (pygame.K_DOWN, pygame.K_s):
                    self.selected = (self.selected + 1) % len(self.options)
                elif event.key == pygame.K_RETURN:
                    return self.activate()
                elif event.key == pygame.K_ESCAPE and self.mode == "pause":
                    return self.previous_state
        return self

    def activate(self):
        choice = self.options[self.selected]

        if self.mode == "main":
            if choice == "Начать трип":
                # Локальный импорт, чтобы избежать циклических зависимостей модулей
                from src.states.gameplay_state import GameplayState
                return GameplayState(self.game)
            elif choice == "Выход":
                pygame.quit()
                sys.exit()

        elif self.mode == "pause":
            if choice == "Продолжить":
                return self.previous_state
            elif choice == "В главное меню":
                return MenuState(self.game, mode="main")
            elif choice == "Выход из игры":
                pygame.quit()
                sys.exit()

        else:  # gameover
            if choice == "В главное меню":
                return MenuState(self.game, mode="main")
            elif choice == "Выход из игры":
                pygame.quit()
                sys.exit()

        return self

    def update(self, dt):
        return self

    def draw(self, surface):
        surface.fill(COLOR_BG)

        title_surf = self.title_font.render(self.title, True, COLOR_UI_GOLD)
        surface.blit(title_surf, (SCREEN_WIDTH // 2 - title_surf.get_width() // 2, 110))

        if self.message:
            msg_surf = self.hint_font.render(self.message, True, COLOR_UI_TEXT)
            surface.blit(msg_surf, (SCREEN_WIDTH // 2 - msg_surf.get_width() // 2, 180))

        for i, opt in enumerate(self.options):
            color = COLOR_UI_GOLD if i == self.selected else COLOR_UI_TEXT
            prefix = "> " if i == self.selected else "  "
            opt_surf = self.font.render(prefix + opt, True, color)
            surface.blit(opt_surf, (SCREEN_WIDTH // 2 - opt_surf.get_width() // 2, 260 + i * 50))

        hint_surf = self.hint_font.render(
            "Стрелки - выбор, Enter - подтвердить" + ("  |  Esc - назад" if self.mode == "pause" else ""),
            True, (150, 150, 160)
        )
        surface.blit(hint_surf, (SCREEN_WIDTH // 2 - hint_surf.get_width() // 2, SCREEN_HEIGHT - 50))
