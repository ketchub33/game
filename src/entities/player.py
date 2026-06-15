# src/entities/player.py
import pygame
from src.entities.entity import Entity
from src.config import (
    COLOR_PLAYER, COLOR_PLAYER_EDEN, TILE_SIZE,
    PLAYER_MAX_HP, PLAYER_BASE_ATTACK, PLAYER_ATTACK_PER_FRAGMENT
)

class Player(Entity):
    def __init__(self, grid_x, grid_y):
        # Передаем родительскому классу позицию, цвет и запас здоровья
        super().__init__(grid_x, grid_y, COLOR_PLAYER, max_hp=PLAYER_MAX_HP)

        # Текущий мир, в котором находится ГГ ("lumina" / "eden")
        # Используется для выбора визуала и оружия
        self.world_mode = "lumina"

        # --- Ресурсы для механики "Трипа" ---
        # Багровая эссенция: собирается в Люмине, тратится на "заправку пробирки"
        self.essence = 0

        # --- Коллекция лора (обрывки криков на диктофоне) ---
        self.lore_fragments = set()

    # --- Эссенция ---
    def add_essence(self, amount=1):
        self.essence += amount

    def use_essence(self, amount=1):
        """Списывает эссенцию, если её достаточно. Возвращает True при успехе."""
        if self.essence >= amount:
            self.essence -= amount
            return True
        return False

    # --- Лор / кассеты ---
    def collect_fragment(self, fragment_id):
        """Добавляет фрагмент лора в коллекцию. Возвращает True, если фрагмент новый."""
        if fragment_id in self.lore_fragments:
            return False
        self.lore_fragments.add(fragment_id)
        return True

    # --- Оружие ---
    @property
    def weapon_name(self):
        """В Эдеме зубочистка превращается в готический кинжал коренного народа."""
        if self.world_mode == "eden":
            return "Готический кинжал"
        return "Зубочистка"

    @property
    def attack_power(self):
        """Базовый урон + бонус от пробудившейся крови предков (фрагменты лора)."""
        return PLAYER_BASE_ATTACK + PLAYER_ATTACK_PER_FRAGMENT * len(self.lore_fragments)

    # --- Отрисовка ---
    def draw(self, surface):
        rect = pygame.Rect(self.pix_x, self.pix_y, TILE_SIZE, TILE_SIZE)
        radius = TILE_SIZE // 2 - 4

        if self.world_mode == "eden":
            color = COLOR_PLAYER_EDEN

            # Светящийся пурпурный ореол - "тело горит пурпурными венами"
            glow = pygame.Surface((TILE_SIZE * 2, TILE_SIZE * 2), pygame.SRCALPHA)
            pygame.draw.circle(glow, (*color, 70), (TILE_SIZE, TILE_SIZE), radius + 8)
            surface.blit(glow, (rect.centerx - TILE_SIZE, rect.centery - TILE_SIZE))

            pygame.draw.circle(surface, color, rect.center, radius)
            # Безликая маска коренного народа - тонкое белое кольцо
            pygame.draw.circle(surface, (240, 240, 255), rect.center, radius, 2)
        else:
            color = COLOR_PLAYER
            pygame.draw.circle(surface, color, rect.center, radius)
