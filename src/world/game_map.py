# src/world/game_map.py
import json
import math
import pygame
from src.config import TILE_SIZE, COLOR_ESSENCE
from src.utils.resource_manager import ResourceManager
from src.entities.npc import NPC


class GameMap:
    TILE_FLOOR = 0
    TILE_WALL = 1
    TILE_TRANSITION = 2
    TILE_ESSENCE = 3

    def __init__(self, filepath):
        self.load_from_file(filepath)

    def load_from_file(self, filepath):
        with open(filepath, 'r', encoding='utf-8') as f:
            data = json.load(f)

        self.name = data.get("name", "Unknown")
        self.grid = data["grid"]
        self.start_x = data["start_x"]
        self.start_y = data["start_y"]
        self.next_level_base = data.get("next_level_base") or data.get("next_level")
        self.width = len(self.grid[0]) if self.grid else 0
        self.height = len(self.grid)

        self.npcs = []
        self.triggers = {}
        self.enemy_spawns = data.get("enemies", [])

        for obj in data.get("objects", []):
            if obj["type"] == "npc":
                npc = NPC(
                    grid_x=obj["x"],
                    grid_y=obj["y"],
                    npc_id=obj["id"],
                    dialogues=obj.get("dialogues", {"0": ["..."]}),
                    color=tuple(obj.get("color", [255, 200, 50]))
                )
                self.npcs.append(npc)
            elif obj["type"] == "trigger":
                self.triggers[(obj["x"], obj["y"])] = {
                    "id": obj["id"],
                    "action": obj.get("action", "")
                }

    def get_npc_adjacent(self, player_x, player_y):
        for npc in self.npcs:
            if npc.is_adjacent(player_x, player_y):
                return npc
        return None

    def get_trigger(self, x, y):
        return self.triggers.get((x, y))

    def is_wall(self, x, y):
        if 0 <= x < self.width and 0 <= y < self.height:
            return self.grid[y][x] == self.TILE_WALL
        return True

    def is_transition(self, x, y):
        if 0 <= x < self.width and 0 <= y < self.height:
            return self.grid[y][x] == self.TILE_TRANSITION
        return False

    def collect_essence(self, x, y):
        if 0 <= x < self.width and 0 <= y < self.height:
            if self.grid[y][x] == self.TILE_ESSENCE:
                self.grid[y][x] = self.TILE_FLOOR
                return True
        return False

    def draw(self, surface):
        ORIGINAL_TILE_SIZE = 32

        for row_idx in range(self.height):
            for col_idx in range(self.width):
                tile = self.grid[row_idx][col_idx]
                x = col_idx * TILE_SIZE
                y = row_idx * TILE_SIZE

                if tile == self.TILE_WALL:
                    img = ResourceManager.get_sprite(
                        "assets/sprites/TX Tileset Wall.png",
                        x=0, y=ORIGINAL_TILE_SIZE,
                        width=ORIGINAL_TILE_SIZE, height=ORIGINAL_TILE_SIZE,
                        scale_size=(TILE_SIZE, TILE_SIZE)
                    )
                    surface.blit(img, (x, y))

                elif tile == self.TILE_FLOOR:
                    img = ResourceManager.get_sprite(
                        "assets/sprites/TX Tileset Stone Ground.png",
                        x=0, y=0,
                        width=ORIGINAL_TILE_SIZE, height=ORIGINAL_TILE_SIZE,
                        scale_size=(TILE_SIZE, TILE_SIZE)
                    )
                    surface.blit(img, (x, y))

                elif tile == self.TILE_TRANSITION:
                    pygame.draw.rect(surface, (0, 255, 0), (x, y, TILE_SIZE, TILE_SIZE))

                elif tile == self.TILE_ESSENCE:
                    img = ResourceManager.get_sprite(
                        "assets/sprites/TX Tileset Stone Ground.png",
                        x=0, y=0,
                        width=ORIGINAL_TILE_SIZE, height=ORIGINAL_TILE_SIZE,
                        scale_size=(TILE_SIZE, TILE_SIZE)
                    )
                    surface.blit(img, (x, y))
                    center = (x + TILE_SIZE // 2, y + TILE_SIZE // 2)
                    pulse = abs(math.sin(pygame.time.get_ticks() / 300.0))
                    radius = int(TILE_SIZE * 0.18 + pulse * TILE_SIZE * 0.08)
                    glow = pygame.Surface((TILE_SIZE, TILE_SIZE), pygame.SRCALPHA)
                    pygame.draw.circle(glow, (*COLOR_ESSENCE, 90), (TILE_SIZE // 2, TILE_SIZE // 2), radius + 6)
                    surface.blit(glow, (x, y))
                    pygame.draw.circle(surface, COLOR_ESSENCE, center, radius)

        for npc in self.npcs:
            npc.draw(surface)
