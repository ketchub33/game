# src/states/gameplay_state.py
import pygame
from src.entities.player import Player
from src.entities.enemy import Enemy
from src.world.game_map import GameMap
from src.core.spawner import find_spawn_positions
from src.states.combat_state import CombatState
from src.states.dialogue_state import DialogueState
from src.states.menu_state import MenuState
from src.core.global_state import GlobalState
from src.ui.hud import draw_hud, draw_npc_hint, draw_radio
import src.config as config


class GameplayState:
    def __init__(self, game=None, hub_state=None, location="level_1"):
        self.game = game
        self.hub_state = hub_state
        self.location = location
        self.block_transition = False
        self.world_mode = "lumina"
        self.enemies = []
        self._first_eden = True
        self._radio_hint = ""
        self._radio_hint_timer = 0.0

        self.load_level_pair(location)

        if hub_state is not None:
            self.player = hub_state.player
            self.player.grid_x = self.current_map.start_x
            self.player.grid_y = self.current_map.start_y
            self.player.pix_x = self.player.grid_x * config.TILE_SIZE
            self.player.pix_y = self.player.grid_y * config.TILE_SIZE
            self.player.is_moving = False
            self.player.world_mode = "lumina"

    def load_level_pair(self, base_name):
        self.map_lumina = GameMap(f"data/maps/{base_name}_lumina.json")
        self.map_eden = GameMap(f"data/maps/{base_name}_eden.json")
        self.current_map = self.map_lumina

        if not hasattr(self, 'player'):
            self.player = Player(self.current_map.start_x, self.current_map.start_y)
            self.player.essence = config.PLAYER_START_ESSENCE

        spawns = self.map_eden.enemy_spawns
        start = (self.map_eden.start_x, self.map_eden.start_y)
        positions = find_spawn_positions(self.map_eden.grid, len(spawns), start)

        self.enemies = []
        for i, e in enumerate(spawns):
            x, y = positions[i] if i < len(positions) else (e["x"], e["y"])
            self.enemies.append(Enemy(
                x, y,
                fragment_id=e["fragment_id"],
                hp=e.get("hp", 40),
                damage=e.get("damage", 12),
                name=e.get("name", "Замученная душа"),
            ))

    def update(self, dt):
        self.player.update(dt)
        if self._radio_hint_timer > 0:
            self._radio_hint_timer -= dt

        if self.block_transition:
            if not self.current_map.is_transition(self.player.grid_x, self.player.grid_y):
                self.block_transition = False

        if not self.player.is_moving:
            if self.current_map.collect_essence(self.player.grid_x, self.player.grid_y):
                self.player.add_essence(1)

        if not self.player.is_moving:
            trigger = self.current_map.get_trigger(self.player.grid_x, self.player.grid_y)
            if trigger and not GlobalState.get_switch(trigger["id"]):
                GlobalState.set_switch(trigger["id"], True)
                result = self.handle_trigger(trigger)
                if result != self:
                    return result

        if not self.player.is_moving and not self.block_transition:
            if self.current_map.is_transition(self.player.grid_x, self.player.grid_y):
                if self.current_map.next_level_base:
                    self.load_level_pair(self.current_map.next_level_base)
                    return self

        if self.world_mode == "eden":
            for enemy in self.enemies:
                enemy.update_ai(dt, self.player, self.current_map)
            if not self.player.is_moving:
                for enemy in self.enemies:
                    if self.player.grid_x == enemy.grid_x and self.player.grid_y == enemy.grid_y:
                        return CombatState(self, enemy)

        return self

    def handle_events(self, events):
        for event in events:
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    return MenuState(self.game, mode="pause",
                                     previous_state=self, hub_state=self.hub_state)

                if event.key == pygame.K_t:
                    if self.world_mode == "lumina":
                        self.enter_eden()
                    else:
                        self.exit_eden()

                if event.key == pygame.K_e:
                    npc = self.current_map.get_npc_adjacent(self.player.grid_x, self.player.grid_y)
                    if npc:
                        lines = npc.get_dialogue(0)
                        return DialogueState(self, lines=lines, speaker=npc.id)

                dx, dy = 0, 0
                if event.key in (pygame.K_LEFT,  pygame.K_a): dx = -1
                elif event.key in (pygame.K_RIGHT, pygame.K_d): dx = 1
                elif event.key in (pygame.K_UP,   pygame.K_w): dy = -1
                elif event.key in (pygame.K_DOWN,  pygame.K_s): dy = 1
                if dx != 0 or dy != 0:
                    self.player.move(dx, dy, self.current_map)

        return self

    def draw(self, surface):
        surface.fill(config.COLOR_BG_EDEN if self.world_mode == "eden" else config.COLOR_BG_LUMINA)
        self.current_map.draw(surface)
        self.player.draw(surface)

        if self.world_mode == "eden":
            for enemy in self.enemies:
                enemy.draw(surface)
            draw_radio(surface, self.player, self.enemies,
                       self._radio_hint, self._radio_hint_timer)

        draw_hud(surface, self.player, self.world_mode)
        npc = self.current_map.get_npc_adjacent(self.player.grid_x, self.player.grid_y)
        if npc:
            draw_npc_hint(surface, "[E] Поговорить")

    def handle_trigger(self, trigger):
        if trigger.get("action") == "cutscene_first_glitch":
            return DialogueState(self, speaker="", lines=[
                "Экран взрывается ядовито-розовым. Звук сменяется низким гулом.",
                "Забор впереди на миг превращается в викторианскую арку, заросшую багровым мхом.",
                "Из темноты — шёпот: \"Дитя...\"",
                "Экран моргает. Снова серо и тихо.",
                "Что это было? Надо быстрее к Друну."
            ])
        return self

    def enter_eden(self):
        self.world_mode = "eden"
        self.player.world_mode = "eden"
        self.current_map = self.map_eden
        if self._first_eden:
            self._first_eden = False
            self._radio_hint = "Друн: Ищи замученные души — они несут обрывки записей. [T] чтобы вернуться."
            self._radio_hint_timer = 5.0

    def exit_eden(self, forced=False):
        self.world_mode = "lumina"
        self.player.world_mode = "lumina"
        self.current_map = self.map_lumina

    def return_to_hub(self):
        if self.world_mode == "eden":
            self.exit_eden()
        if self.hub_state:
            hub = self.hub_state
            hub.player = self.player
            hub.player.grid_x = hub.map.start_x
            hub.player.grid_y = hub.map.start_y
            hub.player.pix_x = hub.player.grid_x * config.TILE_SIZE
            hub.player.pix_y = hub.player.grid_y * config.TILE_SIZE
            hub.player.is_moving = False
            hub.player.world_mode = "lumina"
            GlobalState.save(self.player)
            return hub
        from src.states.hub_state import HubState
        return HubState(self.game, player=self.player)
