# src/states/combat_state.py
import math
import pygame
import pygame_gui
from pygame_gui.elements import UIButton, UITextBox

from src.config import COLOR_HP_BG, COLOR_HP_FILL, COLOR_HP_FILL_ENEMY


class CombatState:
    """
    Боевая система.

    HP игрока и врага хранятся непосредственно в их сущностях
    (player.hp / enemy.hp), поэтому весь прогресс боя сохраняется
    в общем мире, а не теряется при выходе из CombatState.
    """

    def __init__(self, previous_state, enemy):
        self.previous_state = previous_state
        self.enemy = enemy
        self.player = previous_state.player

        # Получаем экран
        self.surface = pygame.display.get_surface()
        self.W, self.H = self.surface.get_size()

        # Инициализация менеджера интерфейса pygame_gui
        self.ui_manager = pygame_gui.UIManager((self.W, self.H))

        self.turn = "player"
        # Когда игрок защищается, следующий удар врага наносит меньше урона
        self.player_defending = False

        # --- НАСТРОЙКА КООРДИНАТ ИНТЕРФЕЙСА (По твоему скетчу) ---

        # 1. Левый нижний угол: Круг действий
        self.action_center = (180, self.H - 160)
        btn_w, btn_h = 110, 40

        # Расставляем кнопки крестиком внутри воображаемого круга
        self.attack_btn = UIButton(
            relative_rect=pygame.Rect((self.action_center[0] - btn_w // 2, self.action_center[1] - 80), (btn_w, btn_h)),
            text=f'Атака ({self.player.weapon_name})',
            manager=self.ui_manager,
            tool_tip_text='Нанести удар пробудившимся оружием'
        )
        self.defend_btn = UIButton(
            relative_rect=pygame.Rect((self.action_center[0] - btn_w // 2, self.action_center[1] + 40), (btn_w, btn_h)),
            text='Защита',
            manager=self.ui_manager
        )
        self.item_btn = UIButton(
            relative_rect=pygame.Rect((self.action_center[0] - btn_w - 10, self.action_center[1] - 20), (btn_w, btn_h)),
            text='Предметы',
            manager=self.ui_manager
        )
        self.special_btn = UIButton(
            relative_rect=pygame.Rect((self.action_center[0] + 10, self.action_center[1] - 20), (btn_w, btn_h)),
            text='Спец. прием',
            manager=self.ui_manager
        )

        # 2. Посередине снизу: Диалоговое окно (широкое)
        dialog_w = self.W - self.action_center[0] - 220
        self.log_box = UITextBox(
            html_text=(
                f"<font color='#E0A0FF'><b>{self.enemy.name}</b></font> "
                f"преграждает вам путь. Из-под её маски сочится багровая эссенция..."
            ),
            relative_rect=pygame.Rect((360, self.H - 180), (dialog_w, 140)),
            manager=self.ui_manager
        )

        # 3. Правый верхний угол: Позиция врага
        self.enemy_center = (self.W - 200, 200)

        # Шрифт для HP-баров
        pygame.font.init()
        self.hp_font = pygame.font.SysFont("Courier New", 18, bold=True)

    def handle_events(self, events):
        for event in events:
            self.ui_manager.process_events(event)

            if event.type == pygame_gui.UI_BUTTON_PRESSED:
                if self.turn == "player":
                    if event.ui_element == self.attack_btn:
                        self.execute_attack()
                    elif event.ui_element == self.defend_btn:
                        self.player_defending = True
                        self.log_box.set_text("Вы уходите в глухую оборону... Следующий удар будет слабее.")
                        self.pass_turn_to_enemy()
                    elif event.ui_element == self.item_btn:
                        self.use_item()
                    elif event.ui_element == self.special_btn:
                        self.log_box.set_text("Кровь предков еще недостаточно пробудилась для спец. приема.")

        return self

    def execute_attack(self):
        damage = self.player.attack_power
        died = self.enemy.take_damage(damage)
        self.log_box.set_text(
            f"Вы бьете {self.player.weapon_name.lower()}! Нанесено {damage} урона. "
            f"У врага осталось {max(0, self.enemy.hp)}/{self.enemy.max_hp} HP."
        )
        if not died:
            self.pass_turn_to_enemy()

    def use_item(self):
        if self.player.use_essence(1):
            heal_amount = 20
            self.player.heal(heal_amount)
            self.log_box.set_text(
                f"Вы выпиваете остатки эссенции из пробирки. "
                f"Стабильность восстановлена: {self.player.hp}/{self.player.max_hp} HP."
            )
            self.pass_turn_to_enemy()
        else:
            self.log_box.set_text("У вас нет эссенции, чтобы использовать как предмет.")

    def pass_turn_to_enemy(self):
        # Блокируем кнопки
        self.attack_btn.disable()
        self.defend_btn.disable()
        self.item_btn.disable()
        self.special_btn.disable()

        self.turn = "enemy"
        self.enemy_timer = pygame.time.get_ticks()

    def update(self, dt):
        # Конвертация времени для pygame_gui
        time_delta = dt / 1000.0 if dt > 10 else dt
        self.ui_manager.update(time_delta)

        # Проверка победы
        if not self.enemy.is_alive():
            print(f"[СЮЖЕТ] {self.enemy.name} повержена! Получен фрагмент записи.")
            if self.player.collect_fragment(self.enemy.fragment_id):
                self.log_box.set_text(
                    "Враг повержен. На диктофон записан новый обрывок крика... "
                    f"Фрагментов собрано: {len(self.player.lore_fragments)}/{len(self.enemy.LORE_FRAGMENTS)}."
                )
            if self.enemy in self.previous_state.enemies:
                self.previous_state.enemies.remove(self.enemy)
            self.player.is_moving = False
            return self.previous_state

        # Логика врага
        if self.turn == "enemy":
            current_time = pygame.time.get_ticks()
            if current_time - getattr(self, 'enemy_timer', current_time) > 2000:  # Ждем 2 секунды
                damage = self.enemy.damage
                if self.player_defending:
                    damage = max(1, damage // 2)
                    self.player_defending = False

                died = self.player.take_damage(damage)
                self.log_box.set_text(
                    f"Душа разрывает ваш разум! Урон: {damage}. "
                    f"Стабильность: {max(0, self.player.hp)}/{self.player.max_hp}."
                )

                # Возвращаем ход
                self.attack_btn.enable()
                self.defend_btn.enable()
                self.item_btn.enable()
                self.special_btn.enable()
                self.turn = "player"

                if died:
                    return self.handle_player_death()

        return self

    def handle_player_death(self):
        """
        ГГ не умирает окончательно - "рассинхрон" выбрасывает его обратно
        в Люмину. Тело частично восстанавливается, но трип прерван.
        """
        print("[СЮЖЕТ] Стабильность достигла нуля! Принудительный рассинхрон.")
        self.player.heal(self.player.max_hp // 2)
        self.previous_state.exit_eden(forced=True)
        return self.previous_state

    # --- ВСПОМОГАТЕЛЬНАЯ ФУНКЦИЯ КРАСИВОЙ ОТРИСОВКИ ---
    def draw_glowing_circle(self, surface, color, center, radius):
        # Тень с жестким смещением (Shadow)
        pygame.draw.circle(surface, (10, 5, 20), (center[0] + 8, center[1] + 8), radius)
        # Основной фон круга (Темно-пурпурный)
        pygame.draw.circle(surface, (35, 15, 45), center, radius)
        # Светящаяся рамка
        pygame.draw.circle(surface, color, center, radius, 3)
        pygame.draw.circle(surface, (255, 255, 255), center, radius - 2, 1)  # Тонкий белый блик

    def draw_hp_bar(self, surface, center, width, height, current, maximum, fill_color, label):
        x = center[0] - width // 2
        y = center[1]

        ratio = max(0.0, min(1.0, current / maximum)) if maximum > 0 else 0.0

        bg_rect = pygame.Rect(x, y, width, height)
        fill_rect = pygame.Rect(x, y, int(width * ratio), height)

        pygame.draw.rect(surface, COLOR_HP_BG, bg_rect, border_radius=4)
        pygame.draw.rect(surface, fill_color, fill_rect, border_radius=4)
        pygame.draw.rect(surface, (255, 255, 255), bg_rect, 2, border_radius=4)

        label_surf = self.hp_font.render(f"{label}: {max(0, current)}/{maximum}", True, (255, 255, 255))
        surface.blit(label_surf, (x, y - 22))

    def draw(self, surface):
        # 1. Заливаем фон багровым светом Эдема
        surface.fill((25, 5, 35))

        # 2. Отрисовка декоративного круга под кнопками действий (Слева снизу)
        self.draw_glowing_circle(surface, (150, 50, 200), self.action_center, 130)

        # 3. Отрисовка подложки под диалоговое окно (Посередине снизу)
        dialog_bg_rect = pygame.Rect(355, self.H - 185, self.W - self.action_center[0] - 210, 150)
        pygame.draw.rect(surface, (10, 5, 20), dialog_bg_rect.move(8, 8), border_radius=10)  # Тень
        pygame.draw.rect(surface, (35, 15, 45), dialog_bg_rect, border_radius=10)  # Фон
        pygame.draw.rect(surface, (150, 50, 200), dialog_bg_rect, 3, border_radius=10)  # Рамка

        # 4. Отрисовка зоны врага (Справа сверху)
        # Рисуем пульсирующий нимб за врагом
        time_glow = (pygame.time.get_ticks() / 500)
        pulse = abs(math.sin(time_glow)) * 10

        self.draw_glowing_circle(surface, (200, 50, 50), self.enemy_center, int(100 + pulse))

        # Заглушка спрайта врага (красный квадрат)
        enemy_rect = pygame.Rect(self.enemy_center[0] - 50, self.enemy_center[1] - 50, 100, 100)
        pygame.draw.rect(surface, (255, 100, 100), enemy_rect, border_radius=15)

        # 5. HP-бары игрока и врага
        self.draw_hp_bar(
            surface, (self.action_center[0], 40), 220, 22,
            self.player.hp, self.player.max_hp, COLOR_HP_FILL, "ГГ"
        )
        self.draw_hp_bar(
            surface, self.enemy_center, 200, 22,
            self.enemy.hp, self.enemy.max_hp, COLOR_HP_FILL_ENEMY, self.enemy.name
        )

        # 6. Отрисовка элементов pygame_gui (поверх всей нашей красоты)
        self.ui_manager.draw_ui(surface)
