# src/states/combat_state.py
import math
import random
import pygame
import src.config as config
from src.core.global_state import GlobalState

SPECIAL_COST = 2
SPECIAL_MULT = 2.5


class CombatState:
    def __init__(self, previous_state, enemy):
        self.previous_state = previous_state
        self.enemy = enemy
        self.player = previous_state.player

        self.W = config.SCREEN_WIDTH
        self.H = config.SCREEN_HEIGHT

        self.turn = "player"
        self.selected = 0
        self.player_defending = False
        self.enemy_defending = False
        self.enemy_timer = 0

        self._shake_x = 0
        self._shake_y = 0
        self._shake_timer = 0.0
        self._flash_timer = 0.0
        self._flash_who = ""

        self.log = (
            f"{self.enemy.name} преграждает путь. "
            f"Совет: Предметы тратят 1 эссенцию — восстанавливают HP."
        )

        pygame.font.init()
        self.font = pygame.font.SysFont("Courier New", 18, bold=True)
        self.font_log = pygame.font.SysFont("Courier New", 15)
        self.font_small = pygame.font.SysFont("Courier New", 13)

    def _actions(self):
        return [
            "Атака",
            "Защита",
            f"Предметы (эсс: {self.player.essence})",
            f"Спец. приём (эсс: {SPECIAL_COST})",
        ]

    def handle_events(self, events):
        for event in events:
            if event.type == pygame.KEYDOWN and self.turn == "player":
                if event.key in (pygame.K_UP, pygame.K_w):
                    self.selected = (self.selected - 1) % 4
                elif event.key in (pygame.K_DOWN, pygame.K_s):
                    self.selected = (self.selected + 1) % 4
                elif event.key == pygame.K_RETURN:
                    if self.selected == 0:
                        self._do_attack()
                    elif self.selected == 1:
                        self._do_defend()
                    elif self.selected == 2:
                        self._do_item()
                    elif self.selected == 3:
                        self._do_special()
        return self

    def _hit_effect(self, who):
        self._shake_timer = 0.3
        self._flash_timer = 0.15
        self._flash_who = who

    def _do_attack(self):
        damage = self.player.get_attack_power()
        if self.enemy_defending:
            damage = max(1, damage // 2)
            self.enemy_defending = False
        self.enemy.take_damage(damage)
        self._hit_effect("enemy")
        self.log = (
            f"Вы бьёте {self.player.get_weapon_name().lower()}! Урон: {damage}. "
            f"У врага {max(0, self.enemy.hp)}/{self.enemy.max_hp} HP."
        )
        if self.enemy.is_alive():
            self._pass_turn()

    def _do_defend(self):
        self.player_defending = True
        self.log = "Глухая оборона. Следующий удар будет слабее."
        self._pass_turn()

    def _do_item(self):
        if self.player.use_essence(1):
            self.player.heal(20)
            self.log = f"Эссенция из пробирки. HP: {self.player.hp}/{self.player.max_hp}."
            self._pass_turn()
        else:
            self.log = "Нет эссенции."

    def _do_special(self):
        if self.player.use_essence(SPECIAL_COST):
            damage = int(self.player.get_attack_power() * SPECIAL_MULT)
            if self.enemy_defending:
                damage = max(1, damage // 2)
                self.enemy_defending = False
            self.enemy.take_damage(damage)
            self._hit_effect("enemy")
            self.log = (
                f"Кровь предков пробуждается! Критический удар: {damage}! "
                f"У врага {max(0, self.enemy.hp)}/{self.enemy.max_hp} HP."
            )
            if self.enemy.is_alive():
                self._pass_turn()
        else:
            self.log = f"Нужно {SPECIAL_COST} эссенции для спец. приёма."

    def _pass_turn(self):
        self.turn = "enemy"
        self.enemy_timer = pygame.time.get_ticks()

    def update(self, dt):
        if self._shake_timer > 0:
            self._shake_timer -= dt
            self._shake_x = random.randint(-4, 4)
            self._shake_y = random.randint(-4, 4)
        else:
            self._shake_x = 0
            self._shake_y = 0

        if self._flash_timer > 0:
            self._flash_timer -= dt

        if not self.enemy.is_alive():
            is_new = GlobalState.collect_fragment(self.enemy.fragment_id)
            if is_new:
                self.player.add_essence(1)
                GlobalState.save(self.player)
            if self.enemy in self.previous_state.enemies:
                self.previous_state.enemies.remove(self.enemy)
            self.player.is_moving = False
            return self.previous_state

        if self.turn == "enemy":
            if pygame.time.get_ticks() - self.enemy_timer > 1500:
                action = self.enemy.choose_combat_action(self.player)
                died = False

                if action == "defend":
                    self.enemy_defending = True
                    self.log = "Душа окутывается багровой дымкой... Следующий удар ослабнет."
                elif action == "heavy":
                    damage = int(self.enemy.damage * 1.5)
                    if self.player_defending:
                        damage = max(1, damage // 2)
                        self.player_defending = False
                    died = self.player.take_damage(damage)
                    self._hit_effect("player")
                    self.log = f"Яростный удар! Урон: {damage}. HP: {max(0, self.player.hp)}/{self.player.max_hp}."
                else:
                    damage = self.enemy.damage
                    if self.player_defending:
                        damage = max(1, damage // 2)
                        self.player_defending = False
                    died = self.player.take_damage(damage)
                    self._hit_effect("player")
                    self.log = f"Душа атакует! Урон: {damage}. HP: {max(0, self.player.hp)}/{self.player.max_hp}."

                self.turn = "player"
                if died:
                    return self._handle_death()

        return self

    def _handle_death(self):
        self.player.heal(self.player.max_hp // 2)
        self.previous_state.exit_eden(forced=True)
        return self.previous_state

    def draw(self, surface):
        surface.fill(config.COLOR_BG_EDEN)

        self._draw_enemy(surface)
        self._draw_hp_bars(surface)
        self._draw_actions(surface)
        self._draw_log(surface)
        self._draw_flash(surface)

    def _draw_enemy(self, surface):
        cx, cy = self.W - 200, 200
        if self._flash_who == "enemy" and self._shake_timer > 0:
            cx += self._shake_x
            cy += self._shake_y

        pulse = abs(math.sin(pygame.time.get_ticks() / 500)) * 10
        r = int(100 + pulse)

        pygame.draw.circle(surface, config.COLOR_BOX_SHADOW, (cx + 8, cy + 8), r)
        pygame.draw.circle(surface, config.COLOR_BG_EDEN, (cx, cy), r)
        pygame.draw.circle(surface, (200, 50, 50), (cx, cy), r, 3)

        enemy_rect = pygame.Rect(cx - 50, cy - 50, 100, 100)
        pygame.draw.rect(surface, (255, 100, 100), enemy_rect, border_radius=15)

        name = self.font_small.render(self.enemy.name, True, config.COLOR_UI_TEXT)
        surface.blit(name, (self.W - 200 - name.get_width() // 2, 280))

    def _draw_hp_bars(self, surface):
        self._draw_bar(surface, 20, 20, 220, "ГГ",
                       self.player.hp, self.player.max_hp, config.COLOR_HP_FILL)
        self._draw_bar(surface, self.W - 240, 20, 220, self.enemy.name,
                       self.enemy.hp, self.enemy.max_hp, config.COLOR_HP_FILL_ENEMY)

    def _draw_bar(self, surface, x, y, w, label, current, maximum, color):
        h = 18
        ratio = max(0.0, min(1.0, current / maximum)) if maximum > 0 else 0.0
        pygame.draw.rect(surface, config.COLOR_HP_BG, (x, y + 22, w, h), border_radius=4)
        pygame.draw.rect(surface, color, (x, y + 22, int(w * ratio), h), border_radius=4)
        pygame.draw.rect(surface, config.COLOR_UI_WHITE, (x, y + 22, w, h), 2, border_radius=4)
        surface.blit(self.font.render(f"{label}: {max(0, current)}/{maximum}",
                                      True, config.COLOR_UI_TEXT), (x, y))

    def _draw_actions(self, surface):
        box_x, box_y = 20, self.H - 200
        box_w, box_h = 300, 180

        pygame.draw.rect(surface, config.COLOR_BOX_BG, (box_x, box_y, box_w, box_h), border_radius=10)
        pygame.draw.rect(surface, config.COLOR_BOX_EDGE, (box_x, box_y, box_w, box_h), 2, border_radius=10)

        actions = self._actions()
        for i, action in enumerate(actions):
            if self.turn == "enemy":
                color = config.COLOR_UI_MUTED
            elif i == self.selected:
                color = config.COLOR_UI_GOLD
            else:
                color = config.COLOR_UI_TEXT

            prefix = "> " if i == self.selected and self.turn == "player" else "  "
            surface.blit(self.font.render(prefix + action, True, color),
                         (box_x + 14, box_y + 16 + i * 38))

        hint_text = "Ход врага..." if self.turn == "enemy" else "↑↓ выбор  Enter действие"
        hint = self.font_small.render(hint_text, True, config.COLOR_UI_MUTED)
        surface.blit(hint, (box_x + 14, box_y + box_h - 24))

    def _draw_log(self, surface):
        box_x = 340
        box_y = self.H - 200
        box_w = self.W - box_x - 20
        box_h = 180

        pygame.draw.rect(surface, config.COLOR_BOX_BG, (box_x, box_y, box_w, box_h), border_radius=10)
        pygame.draw.rect(surface, config.COLOR_BOX_EDGE, (box_x, box_y, box_w, box_h), 2, border_radius=10)

        words = self.log.split()
        lines, cur = [], ""
        for w in words:
            test = cur + (" " if cur else "") + w
            if self.font_log.size(test)[0] > box_w - 28:
                lines.append(cur)
                cur = w
            else:
                cur = test
        if cur:
            lines.append(cur)

        for i, line in enumerate(lines):
            surface.blit(self.font_log.render(line, True, config.COLOR_UI_TEXT),
                         (box_x + 14, box_y + 14 + i * 22))

    def _draw_flash(self, surface):
        if self._flash_timer <= 0:
            return
        flash = pygame.Surface((self.W, self.H), pygame.SRCALPHA)
        if self._flash_who == "player":
            flash.fill((255, 50, 50, 60))
        else:
            flash.fill((255, 255, 255, 50))
        surface.blit(flash, (0, 0))
