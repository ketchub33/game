# src/entities/player.py
from src.entities.entity import Entity
from src.config import COLOR_PLAYER

class Player(Entity):
    def __init__(self, grid_x, grid_y):
        # Передаем родительскому классу позицию и цвет
        super().__init__(grid_x, grid_y, COLOR_PLAYER)