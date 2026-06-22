# tests/test_enemy_ai.py
import pygame
pygame.init()
pygame.display.set_mode((100, 100))

from src.entities.enemy import Enemy
from src.entities.player import Player
from src.world.game_map import GameMap


def _make_open_map():
    return GameMap("data/maps/level_1_eden.json")


def test_enemy_chases_when_player_close():
    enemy = Enemy(5, 5, fragment_id=0)
    player = Player(7, 5)
    game_map = _make_open_map()

    old_x = enemy.grid_x
    old_y = enemy.grid_y
    for i in range(20):
        enemy.update_ai(0.5, player, game_map)

    moved = (enemy.grid_x != old_x) or (enemy.grid_y != old_y)
    assert moved


def test_enemy_moves_toward_player():
    enemy = Enemy(5, 5, fragment_id=0)
    player = Player(8, 5)
    game_map = _make_open_map()

    for i in range(20):
        enemy.update_ai(0.5, player, game_map)

    dist_after = enemy.get_dist(player.grid_x, player.grid_y)
    assert dist_after <= 3


def test_enemy_stays_near_spawn_when_player_far():
    enemy = Enemy(5, 5, fragment_id=0)
    player = Player(18, 13)
    game_map = _make_open_map()

    for i in range(50):
        enemy.update_ai(1.5, player, game_map)

    dist = enemy.get_dist(5, 5)
    assert dist <= Enemy.PATROL_RANGE


def test_enemy_returns_after_losing_player():
    enemy = Enemy(5, 5, fragment_id=0)
    player = Player(7, 5)
    game_map = _make_open_map()

    for i in range(10):
        enemy.update_ai(0.5, player, game_map)

    player.grid_x = 18
    player.grid_y = 13
    for i in range(40):
        enemy.update_ai(1.5, player, game_map)

    dist = enemy.get_dist(5, 5)
    assert dist <= Enemy.PATROL_RANGE + 2
