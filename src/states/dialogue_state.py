# src/states/dialogue_state.py
import pygame
import src.config as config


class DialogueState:
    def __init__(self, previous_state, lines: list, speaker: str = "", on_close=""):
        self.previous_state = previous_state
        self.lines = lines
        self.speaker = speaker
        self.current = 0
        self.on_close = on_close

        pygame.font.init()
        self.font_name = pygame.font.SysFont("Courier New", 18, bold=True)
        self.font_text = pygame.font.SysFont("Courier New", 16)
        self.font_hint = pygame.font.SysFont("Courier New", 13)

        box_h = 130
        margin = 20
        self.box_rect = pygame.Rect(margin, config.SCREEN_HEIGHT - box_h - margin,
                                    config.SCREEN_WIDTH - margin * 2, box_h)

    def handle_events(self, events):
        for event in events:
            if event.type == pygame.KEYDOWN:
                if event.key in (pygame.K_e, pygame.K_SPACE, pygame.K_RETURN):
                    self.current += 1
                    if self.current >= len(self.lines):
                        if self.on_close:
                            return self.on_close()
                        return self.previous_state
        return self

    def update(self, dt):
        return self

    def draw(self, surface):
        self.previous_state.draw(surface)

        shadow = self.box_rect.move(5, 5)
        pygame.draw.rect(surface, (0, 0, 0, 120), shadow, border_radius=10)
        pygame.draw.rect(surface, config.COLOR_BOX_BG, self.box_rect, border_radius=10)
        pygame.draw.rect(surface, config.COLOR_BOX_EDGE, self.box_rect, 2, border_radius=10)

        if self.speaker:
            name_surf = self.font_name.render(self.speaker, True, (220, 160, 255))
            surface.blit(name_surf, (self.box_rect.x + 14, self.box_rect.y - 24))

        raw = self.lines[self.current] if self.current < len(self.lines) else ""
        max_w = self.box_rect.width - 28
        wrapped = []
        for line in raw.split("\n"):
            words = line.split()
            cur = ""
            for w in words:
                test = cur + (" " if cur else "") + w
                if self.font_text.size(test)[0] > max_w:
                    wrapped.append(cur)
                    cur = w
                else:
                    cur = test
            if cur:
                wrapped.append(cur)
        for i, line in enumerate(wrapped):
            surface.blit(self.font_text.render(line, True, config.COLOR_UI_TEXT),
                         (self.box_rect.x + 14, self.box_rect.y + 14 + i * 22))

        remaining = len(self.lines) - self.current - 1
        hint = "[ E / Space — далее ]" if remaining > 0 else "[ E / Space — закрыть ]"
        hint_surf = self.font_hint.render(hint, True, config.COLOR_UI_MUTED)
        surface.blit(hint_surf, (self.box_rect.right - hint_surf.get_width() - 14,
                                  self.box_rect.bottom - 22))
