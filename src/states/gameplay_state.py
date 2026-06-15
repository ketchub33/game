# src/states/gameplay_state.py
import pygame
from src.entities.player import Player
from src.entities.enemy import Enemy
from src.world.game_map import GameMap
from src.states.combat_state import CombatState
from src.states.menu_state import MenuState
import src.config as config


class GameplayState:
    def __init__(self, game=None):
        self.game = game
        self.block_transition = False  # Флаг защиты от повторного перехода
        self.world_mode = "lumina"
        self.enemies = []

        self.trip_duration = config.TRIP_DURATION
        self.trip_start_ticks = 0
        self.time_left = 0.0

        pygame.font.init()
        self.font = pygame.font.SysFont("Courier New", 24, bold=True)
        self.hud_font = pygame.font.SysFont("Courier New", 18, bold=True)

        self.load_level_pair("level_1")

    def load_level_pair(self, base_name):
        """Синхронно загружает обе версии локации и переносит игрока"""
        print(f"[СИСТЕМА] Загрузка локации: {base_name}")
        self.map_lumina = GameMap(f"data/maps/{base_name}_lumina.json")
        self.map_eden = GameMap(f"data/maps/{base_name}_eden.json")

        self.current_map = self.map_lumina if self.world_mode == "lumina" else self.map_eden

        if not hasattr(self, 'player'):
            self.player = Player(self.current_map.start_x, self.current_map.start_y)
        else:
            # 1. Обновляем логическую позицию
            self.player.grid_x = self.current_map.start_x
            self.player.grid_y = self.current_map.start_y

            # 2. Обновляем визуальную позицию (используем поля pix_x/y)
            self.player.pix_x = self.player.grid_x * config.TILE_SIZE
            self.player.pix_y = self.player.grid_y * config.TILE_SIZE

            # 3. Сбрасываем флаги движения
            self.player.is_moving = False

        self.player.world_mode = self.world_mode

        # Загрузка врагов уровня (каждый враг несет свой обрывок лора)
        if base_name == "level_1":
            self.enemies = [Enemy(3, 3, fragment_id=0, hp=40, damage=12, name="Замученная душа")]
        else:
            self.enemies = []

    def update(self, dt):
        if self.world_mode == "eden":
            seconds_passed = (pygame.time.get_ticks() - self.trip_start_ticks) / 1000.0
            self.time_left = self.trip_duration - seconds_passed
            if self.time_left <= 0:
                next_state = self.exit_eden(forced=True)
                if next_state is not None:
                    return next_state

        self.player.update(dt)

        # Снимаем блокировку, если игрок сошел с тайла перехода
        if self.block_transition:
            if not self.current_map.is_transition(self.player.grid_x, self.player.grid_y):
                self.block_transition = False

        # Сбор эссенции в Люмине: подошел на клетку с источником - забрал в "пробирку"
        if self.world_mode == "lumina" and not self.player.is_moving:
            if self.current_map.collect_essence(self.player.grid_x, self.player.grid_y):
                self.player.add_essence(1)
                print(f"[РЕСУРСЫ] Собрана эссенция. Всего: {self.player.essence}")

        # Логика перехода между локациями
        if not self.player.is_moving and not self.block_transition:
            if self.current_map.is_transition(self.player.grid_x, self.player.grid_y):
                if self.current_map.next_level_base:
                    self.load_level_pair(self.current_map.next_level_base)
                    return self

        if self.world_mode == "eden":
            for enemy in self.enemies:
                enemy.update(dt)
            if not self.player.is_moving:
                for enemy in self.enemies:
                    if self.player.grid_x == enemy.grid_x and self.player.grid_y == enemy.grid_y:
                        return CombatState(self, enemy)
        return self

    def draw(self, surface):
        if self.world_mode == "lumina":
            surface.fill((40, 44, 52))
        else:
            surface.fill((25, 5, 35))

        self.current_map.draw(surface)
        self.player.draw(surface)

        if self.world_mode == "eden":
            for enemy in self.enemies:
                enemy.draw(surface)
            timer_text = self.font.render(f"СТАБИЛЬНОСТЬ: {max(0.0, self.time_left):.1f}s", True, (200, 100, 255))
            surface.blit(timer_text, (20, 20))

        self.draw_hud(surface)

    def draw_hud(self, surface):
        """Полоса HP игрока + счетчик эссенции и собранных фрагментов лора."""
        # --- HP бар ---
        bar_w, bar_h = 200, 18
        x, y = 20, config.SCREEN_HEIGHT - 40

        ratio = max(0.0, min(1.0, self.player.hp / self.player.max_hp))
        bg_rect = pygame.Rect(x, y, bar_w, bar_h)
        fill_rect = pygame.Rect(x, y, int(bar_w * ratio), bar_h)

        pygame.draw.rect(surface, config.COLOR_HP_BG, bg_rect, border_radius=4)
        pygame.draw.rect(surface, config.COLOR_HP_FILL, fill_rect, border_radius=4)
        pygame.draw.rect(surface, (255, 255, 255), bg_rect, 2, border_radius=4)

        hp_label = self.hud_font.render(f"HP: {self.player.hp}/{self.player.max_hp}", True, config.COLOR_UI_TEXT)
        surface.blit(hp_label, (x, y - 22))

        # --- Эссенция ---
        essence_label = self.hud_font.render(
            f"Эссенция: {self.player.essence}  [T - трип]", True, config.COLOR_ESSENCE
        )
        surface.blit(essence_label, (x + bar_w + 30, y - 2))

        # --- Фрагменты лора ---
        fragments_label = self.hud_font.render(
            f"Кассеты: {len(self.player.lore_fragments)}/{len(Enemy.LORE_FRAGMENTS)}",
            True, config.COLOR_UI_GOLD
        )
        surface.blit(fragments_label, (x + bar_w + 30, y - 24))

    def handle_events(self, events):
        for event in events:
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    return MenuState(self.game, mode="pause", previous_state=self)

                if event.key == pygame.K_t:
                    if self.world_mode == "lumina":
                        self.enter_eden()
                    elif self.world_mode == "eden":
                        self.exit_eden(forced=False)

                dx, dy = 0, 0
                if event.key in (pygame.K_LEFT, pygame.K_a): dx = -1
                elif event.key in (pygame.K_RIGHT, pygame.K_d): dx = 1
                elif event.key in (pygame.K_UP, pygame.K_w): dy = -1
                elif event.key in (pygame.K_DOWN, pygame.K_s): dy = 1
                if dx != 0 or dy != 0:
                    self.player.move(dx, dy, self.current_map)
        return self

    def enter_eden(self):
        """
        Заправляет 'пробирку' багровой эссенцией и переносит ГГ в Эдем.
        Требует хотя бы 1 единицу эссенции - без неё трип невозможен.
        """
        if not self.player.use_essence(1):
            print("[СИСТЕМА] Недостаточно эссенции для трипа!")
            return

        self.world_mode = "eden"
        self.player.world_mode = "eden"
        self.current_map = self.map_eden
        self.trip_start_ticks = pygame.time.get_ticks()
        self.time_left = self.trip_duration

    def exit_eden(self, forced=False):
        """
        Возвращает ГГ в Люмину.
        forced=True - "рассинхрон" (таймер трипа истек или ГГ был сбит в бою):
        наносит урон по стабильности и отбрасывает игрока на старт локации.
        """
        self.world_mode = "lumina"
        self.player.world_mode = "lumina"
        self.current_map = self.map_lumina

        if forced:
            print("[СЮЖЕТ] РАССИНХРОН!")
            self.player.grid_x = self.map_lumina.start_x
            self.player.grid_y = self.map_lumina.start_y
            self.player.pix_x = self.player.grid_x * config.TILE_SIZE
            self.player.pix_y = self.player.grid_y * config.TILE_SIZE
            self.player.is_moving = False
            self.block_transition = False

            died = self.player.take_damage(config.DESYNC_DAMAGE)
            if died:
                # Стабильность исчерпана окончательно - откат к главному меню
                self.player.heal()
                self.player.essence = 0
                return MenuState(
                    self.game, mode="gameover",
                    message="Рассинхрон оказался слишком силен. ГГ пришел в себя в кресле Друна."
                )

        return self
