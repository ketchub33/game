# src/entities/npc.py
import pygame
from src.config import TILE_SIZE


class NPC:
    def __init__(self, grid_x, grid_y, npc_id, dialogues, color=(255, 200, 50)):
        self.grid_x = grid_x
        self.grid_y = grid_y
        self.id = npc_id
        self.dialogues = dialogues
        self.color = color

    def get_dialogue(self, level=0):
        for lvl in range(level, -1, -1):
            key = str(lvl)
            if key in self.dialogues:
                return self.dialogues[key]
        return ["..."]

    def is_adjacent(self, player_x, player_y):
        return abs(self.grid_x - player_x) + abs(self.grid_y - player_y) == 1

    def draw(self, surface):
        x = self.grid_x * TILE_SIZE
        y = self.grid_y * TILE_SIZE
        center = (x + TILE_SIZE // 2, y + TILE_SIZE // 2)
        pygame.draw.circle(surface, self.color, center, TILE_SIZE // 2 - 6)
        pygame.draw.circle(surface, (255, 255, 255), (center[0], center[1] - TILE_SIZE // 2 + 2), 3)
