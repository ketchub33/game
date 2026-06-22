# src/entities/player.py
import pygame
from src.entities.entity import Entity
from src.config import COLOR_PLAYER, COLOR_PLAYER_EDEN, TILE_SIZE, PLAYER_MAX_HP, PLAYER_BASE_ATTACK, PLAYER_ATTACK_PER_FRAGMENT
from src.core.global_state import GlobalState


class Player(Entity):
    def __init__(self, grid_x, grid_y):
        super().__init__(grid_x, grid_y, COLOR_PLAYER, max_hp=PLAYER_MAX_HP)
        self.world_mode = "lumina"
        self.essence = 0

    def add_essence(self, amount=1):
        self.essence += amount

    def use_essence(self, amount=1):
        if self.essence >= amount:
            self.essence -= amount
            return True
        return False

    def get_weapon_name(self):
        if self.world_mode == "eden":
            return "Готический кинжал"
        else:
            return "Зубочистка"

    def get_attack_power(self):
        bonus = PLAYER_ATTACK_PER_FRAGMENT * len(GlobalState.lore_fragments)
        return PLAYER_BASE_ATTACK + bonus

    def draw(self, surface):
        rect = pygame.Rect(self.pix_x, self.pix_y, TILE_SIZE, TILE_SIZE)
        radius = TILE_SIZE // 2 - 4

        if self.world_mode == "eden":
            color = COLOR_PLAYER_EDEN
            glow_color = (color[0], color[1], color[2], 70)
            glow = pygame.Surface((TILE_SIZE * 2, TILE_SIZE * 2), pygame.SRCALPHA)
            pygame.draw.circle(glow, glow_color, (TILE_SIZE, TILE_SIZE), radius + 8)
            surface.blit(glow, (rect.centerx - TILE_SIZE, rect.centery - TILE_SIZE))
            pygame.draw.circle(surface, color, rect.center, radius)
            pygame.draw.circle(surface, (240, 240, 255), rect.center, radius, 2)
        else:
            pygame.draw.circle(surface, COLOR_PLAYER, rect.center, radius)
