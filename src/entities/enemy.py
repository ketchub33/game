# src/entities/enemy.py
from src.entities.entity import Entity

class Enemy(Entity):
    def __init__(self, grid_x, grid_y):
        # Дадим врагу фиолетовый цвет, чтобы отличать от игрока
        super().__init__(grid_x, grid_y, (150, 40, 200))
        self.name = "Злобный Слайм"
        self.hp = 10