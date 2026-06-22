# src/states/menu_state.py
import sys
import pygame
import src.config as config
from src.core.global_state import GlobalState


class MenuState:
    def __init__(self, game=None, mode="main", previous_state=None, message="", hub_state=None):
        self.game = game
        self.mode = mode
        self.previous_state = previous_state
        self.message = message
        self.hub_state = hub_state

        pygame.font.init()
        self.title_font = pygame.font.SysFont("Courier New", 48, bold=True)
        self.font = pygame.font.SysFont("Courier New", 28, bold=True)
        self.hint_font = pygame.font.SysFont("Courier New", 18)

        self.selected = 0

        if mode == "main":
            self.title = "ЭДЕМ: ГЛАВА 1"
            self.options = []
            if GlobalState.has_save():
                self.options.append("Продолжить")
            self.options += ["Новая игра", "Выход"]
        elif mode == "pause":
            self.title = "ПАУЗА"
            self.options = ["Продолжить"]
            if hub_state is not None:
                self.options.append("В лабораторию")
            self.options += ["Сохранить", "В главное меню", "Выход из игры"]
        elif mode == "victory":
            self.title = "ГЛАВА 1 ЗАВЕРШЕНА"
            self.message = "Все кассеты собраны. Правда раскрыта."
            self.options = ["В главное меню", "Выход"]
        else:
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
            if choice == "Продолжить":
                GlobalState.load()
                from src.states.hub_state import HubState
                return HubState(self.game, from_save=True)
            elif choice == "Новая игра":
                GlobalState.reset()
                from src.states.hub_state import HubState
                return HubState(self.game)
            elif choice == "Выход":
                pygame.quit()
                sys.exit()

        elif self.mode == "pause":
            if choice == "Продолжить":
                return self.previous_state
            elif choice == "В лабораторию":
                return self.previous_state.return_to_hub()
            elif choice == "Сохранить":
                if hasattr(self.previous_state, 'player'):
                    GlobalState.save(self.previous_state.player)
                else:
                    GlobalState.save()
                self.message = "Игра сохранена."
            elif choice == "В главное меню":
                return MenuState(self.game, mode="main")
            elif choice == "Выход из игры":
                pygame.quit()
                sys.exit()

        else:
            if choice == "В главное меню":
                return MenuState(self.game, mode="main")
            elif choice == "Выход из игры":
                pygame.quit()
                sys.exit()

        return self

    def update(self, dt):
        return self

    def draw(self, surface):
        surface.fill(config.COLOR_BG)

        title_surf = self.title_font.render(self.title, True, config.COLOR_UI_GOLD)
        surface.blit(title_surf, (config.SCREEN_WIDTH // 2 - title_surf.get_width() // 2, 110))

        if self.message:
            msg_surf = self.hint_font.render(self.message, True, config.COLOR_UI_TEXT)
            surface.blit(msg_surf, (config.SCREEN_WIDTH // 2 - msg_surf.get_width() // 2, 180))

        for i, opt in enumerate(self.options):
            color = config.COLOR_UI_GOLD if i == self.selected else config.COLOR_UI_TEXT
            prefix = "> " if i == self.selected else "  "
            opt_surf = self.font.render(prefix + opt, True, color)
            surface.blit(opt_surf, (config.SCREEN_WIDTH // 2 - opt_surf.get_width() // 2, 260 + i * 50))

        hint_surf = self.hint_font.render(
            "Стрелки - выбор, Enter - подтвердить" + ("  |  Esc - назад" if self.mode == "pause" else ""),
            True, config.COLOR_UI_MUTED
        )
        surface.blit(hint_surf, (config.SCREEN_WIDTH // 2 - hint_surf.get_width() // 2, config.SCREEN_HEIGHT - 50))
