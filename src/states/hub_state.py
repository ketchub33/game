# src/states/hub_state.py
import pygame
from src.world.game_map import GameMap
from src.entities.player import Player
from src.entities.enemy import Enemy
from src.core.global_state import GlobalState
from src.states.menu_state import MenuState
from src.states.dialogue_state import DialogueState
from src.ui.hud import draw_hud, draw_npc_hint
import src.config as config

_OVERLAY = (0, 0, 0, 160)

LOCATIONS = [
    {"id": "level_1", "name": "Окраины города",
     "desc": "Заброшенный промрайон. Чувствуешь сочащуюся эссенцию."},
    {"id": "level_2", "name": "Южные гаражи",
     "desc": "Заброшенный гаражный комплекс. Земля светится красным."},
]


class LocationMenuState:
    def __init__(self, hub_state):
        self.hub = hub_state
        self.game = hub_state.game
        self.selected = 0

        pygame.font.init()
        self.font_title = pygame.font.SysFont("Courier New", 26, bold=True)
        self.font_item  = pygame.font.SysFont("Courier New", 22, bold=True)
        self.font_desc  = pygame.font.SysFont("Courier New", 15)
        self.font_hint  = pygame.font.SysFont("Courier New", 14)

        bw, bh = 500, 280
        self.box = pygame.Rect(
            config.SCREEN_WIDTH  // 2 - bw // 2,
            config.SCREEN_HEIGHT // 2 - bh // 2,
            bw, bh
        )

    def handle_events(self, events):
        for event in events:
            if event.type == pygame.KEYDOWN:
                if event.key in (pygame.K_UP, pygame.K_w):
                    self.selected = (self.selected - 1) % len(LOCATIONS)
                elif event.key in (pygame.K_DOWN, pygame.K_s):
                    self.selected = (self.selected + 1) % len(LOCATIONS)
                elif event.key == pygame.K_RETURN:
                    from src.states.gameplay_state import GameplayState
                    loc = LOCATIONS[self.selected]
                    return GameplayState(self.game, hub_state=self.hub, location=loc["id"])
                elif event.key == pygame.K_ESCAPE:
                    return self.hub
        return self

    def update(self, dt):
        return self

    def draw(self, surface):
        self.hub.draw(surface)

        overlay = pygame.Surface((config.SCREEN_WIDTH, config.SCREEN_HEIGHT), pygame.SRCALPHA)
        overlay.fill(_OVERLAY)
        surface.blit(overlay, (0, 0))

        pygame.draw.rect(surface, config.COLOR_BOX_BG,   self.box, border_radius=10)
        pygame.draw.rect(surface, config.COLOR_BOX_EDGE, self.box, 2, border_radius=10)

        pad = 20
        y = self.box.top + pad

        title = self.font_title.render("Друниэль: куда идём?", True, config.COLOR_UI_GOLD)
        surface.blit(title, (self.box.left + pad, y))
        y += title.get_height() + 12

        pygame.draw.line(surface, config.COLOR_BOX_EDGE,
                         (self.box.left + pad, y), (self.box.right - pad, y))
        y += 12

        for i, loc in enumerate(LOCATIONS):
            color  = config.COLOR_UI_GOLD if i == self.selected else config.COLOR_UI_TEXT
            prefix = "> " if i == self.selected else "  "
            surface.blit(self.font_item.render(prefix + loc["name"], True, color),
                         (self.box.left + pad, y))
            y += self.font_item.get_height() + 4
            if i == self.selected:
                surface.blit(self.font_desc.render(loc["desc"], True, (160, 140, 180)),
                             (self.box.left + pad + 18, y))
                y += self.font_desc.get_height() + 8

        hint = self.font_hint.render("Enter — выбрать    Esc — назад", True, (100, 80, 130))
        surface.blit(hint, (self.box.right - hint.get_width() - pad,
                             self.box.bottom - hint.get_height() - 10))


class CassetteMenuState:
    def __init__(self, hub_state):
        self.hub = hub_state
        self.player = hub_state.player
        self.selected = 0
        self.reading = False

        pygame.font.init()
        self.font_title = pygame.font.SysFont("Courier New", 26, bold=True)
        self.font_item  = pygame.font.SysFont("Courier New", 20, bold=True)
        self.font_text  = pygame.font.SysFont("Courier New", 15)
        self.font_hint  = pygame.font.SysFont("Courier New", 14)

    def _fragments(self):
        return sorted(GlobalState.lore_fragments)

    def handle_events(self, events):
        frags = self._fragments()
        for event in events:
            if event.type == pygame.KEYDOWN:
                if self.reading:
                    if event.key in (pygame.K_ESCAPE, pygame.K_e, pygame.K_SPACE, pygame.K_RETURN):
                        self.reading = False
                else:
                    if event.key in (pygame.K_UP, pygame.K_w) and frags:
                        self.selected = (self.selected - 1) % len(frags)
                    elif event.key in (pygame.K_DOWN, pygame.K_s) and frags:
                        self.selected = (self.selected + 1) % len(frags)
                    elif event.key in (pygame.K_RETURN, pygame.K_e) and frags:
                        self.reading = True
                    elif event.key == pygame.K_ESCAPE:
                        return self.hub
        return self

    def update(self, dt):
        return self

    def draw(self, surface):
        self.hub.draw(surface)

        overlay = pygame.Surface((config.SCREEN_WIDTH, config.SCREEN_HEIGHT), pygame.SRCALPHA)
        overlay.fill(_OVERLAY)
        surface.blit(overlay, (0, 0))

        bw, bh = 560, 360
        box = pygame.Rect(config.SCREEN_WIDTH // 2 - bw // 2,
                          config.SCREEN_HEIGHT // 2 - bh // 2, bw, bh)
        pygame.draw.rect(surface, config.COLOR_BOX_BG,            box, border_radius=10)
        pygame.draw.rect(surface, (80, 160, 230), box, 2, border_radius=10)

        frags = self._fragments()
        total = len(Enemy.LORE_FRAGMENTS)
        pad = 20

        title = self.font_title.render(f"Кассеты: {len(frags)}/{total}", True, (100, 200, 255))
        surface.blit(title, (box.left + pad, box.top + pad))

        if not frags:
            surface.blit(self.font_item.render("Нет записей. Победи врагов в Эдеме.",
                                               True, (160, 140, 170)),
                         (box.left + pad, box.top + 80))

        elif self.reading:
            frag_id = frags[self.selected]
            surface.blit(self.font_item.render(f"Кассета #{frag_id + 1}", True, config.COLOR_UI_GOLD),
                         (box.left + pad, box.top + 70))
            self._draw_wrapped(surface, Enemy.LORE_FRAGMENTS[frag_id],
                               box.left + pad, box.top + 106, bw - pad * 2)
            hint = self.font_hint.render("[ E / Esc — назад ]", True, (100, 80, 130))
            surface.blit(hint, (box.right - hint.get_width() - pad, box.bottom - 26))

        else:
            max_visible = 6
            scroll = max(0, self.selected - max_visible + 1)
            visible = list(enumerate(frags))[scroll:scroll + max_visible]
            for row, (i, frag_id) in enumerate(visible):
                color  = config.COLOR_UI_GOLD if i == self.selected else config.COLOR_UI_TEXT
                prefix = "> " if i == self.selected else "  "
                surface.blit(self.font_item.render(f"{prefix}Кассета #{frag_id + 1}", True, color),
                             (box.left + pad, box.top + 70 + row * 38))
            if scroll > 0:
                surface.blit(self.font_hint.render("▲", True, config.COLOR_UI_MUTED),
                             (box.right - pad - 16, box.top + 60))
            if scroll + max_visible < len(frags):
                surface.blit(self.font_hint.render("▼", True, config.COLOR_UI_MUTED),
                             (box.right - pad - 16, box.top + 70 + max_visible * 38 - 10))
            hint = self.font_hint.render("Enter — слушать    Esc — выйти", True, config.COLOR_UI_MUTED)
            surface.blit(hint, (box.right - hint.get_width() - pad, box.bottom - 26))

    def _draw_wrapped(self, surface, text, x, y, max_w):
        words, lines, cur = text.split(), [], ""
        for w in words:
            test = cur + (" " if cur else "") + w
            if self.font_text.size(test)[0] > max_w:
                lines.append(cur)
                cur = w
            else:
                cur = test
        if cur:
            lines.append(cur)
        for i, line in enumerate(lines):
            surface.blit(self.font_text.render(line, True, config.COLOR_UI_TEXT), (x, y + i * 22))


class HubState:
    def __init__(self, game, player=None, from_save=False):
        self.game = game
        self.map = GameMap("data/maps/hub.json")

        if player is None:
            self.player = Player(self.map.start_x, self.map.start_y)
            if from_save:
                self.player.hp = GlobalState.player_hp
                self.player.essence = GlobalState.player_essence
            else:
                self.player.essence = config.PLAYER_START_ESSENCE
        else:
            self.player = player
            self.player.grid_x = self.map.start_x
            self.player.grid_y = self.map.start_y
            self.player.pix_x = self.player.grid_x * config.TILE_SIZE
            self.player.pix_y = self.player.grid_y * config.TILE_SIZE
            self.player.is_moving = False
            self.player.world_mode = "lumina"

        GlobalState.save(self.player)

    def handle_events(self, events):
        for event in events:
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    return MenuState(self.game, mode="pause", previous_state=self)

                if event.key == pygame.K_e:
                    npc = self.map.get_npc_adjacent(self.player.grid_x, self.player.grid_y)
                    if npc:
                        if npc.id == "druniel":
                            return self.talk_to_druniel(npc)
                        elif npc.id == "cassette_player":
                            return CassetteMenuState(self)

                dx, dy = 0, 0
                if event.key in (pygame.K_LEFT,  pygame.K_a): dx = -1
                elif event.key in (pygame.K_RIGHT, pygame.K_d): dx = 1
                elif event.key in (pygame.K_UP,   pygame.K_w): dy = -1
                elif event.key in (pygame.K_DOWN,  pygame.K_s): dy = 1
                if dx != 0 or dy != 0:
                    self.player.move(dx, dy, self.map)

        return self

    def update(self, dt):
        self.player.update(dt)
        return self

    def draw(self, surface):
        surface.fill(config.COLOR_BG_HUB)
        self.map.draw(surface)
        self.player.draw(surface)
        draw_hud(surface, self.player)
        npc = self.map.get_npc_adjacent(self.player.grid_x, self.player.grid_y)
        if npc:
            label = "[E] Говорить с Друниэлем" if npc.id == "druniel" else "[E] Слушать кассеты"
            draw_npc_hint(surface, label)

    def talk_to_druniel(self, npc):
        all_collected = len(GlobalState.lore_fragments) >= len(Enemy.LORE_FRAGMENTS)

        if all_collected:
            final_lines = [
                "Ты собрал все записи. Каждый крик, каждый шёпот.",
                "Теперь ты знаешь правду. Люмина — ложь. Эдем — рана.",
                "Палач распял себя, чтобы удержать эту иллюзию. Но стены рушатся.",
                "Что делать дальше — решать тебе. Но назад дороги нет.",
                "Глава 1 окончена.",
            ]
            return DialogueState(self, speaker="Друниэль", lines=final_lines,
                                 on_close=self.show_victory)

        lines = npc.get_dialogue(0)
        return DialogueState(self, lines=lines, speaker="Друниэль",
                             on_close=self.show_location_menu)

    def show_victory(self):
        return MenuState(self.game, mode="victory")

    def show_location_menu(self):
        return LocationMenuState(self)

    def return_to_hub(self):
        return self
