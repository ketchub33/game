# tests/test_combat.py
import pygame
pygame.init()
pygame.display.set_mode((100, 100))

from src.entities.player import Player
from src.entities.enemy import Enemy


def test_player_attack_kills_enemy():
    player = Player(0, 0)
    enemy = Enemy(1, 0, fragment_id=0, hp=10, damage=5)
    died = enemy.take_damage(player.get_attack_power())
    assert died is True
    assert enemy.hp == 0


def test_enemy_attack_damages_player():
    player = Player(0, 0)
    old_hp = player.hp
    player.take_damage(12)
    assert player.hp == old_hp - 12


def test_player_heal():
    player = Player(0, 0)
    player.take_damage(50)
    player.heal(20)
    assert player.hp == 70


def test_player_heal_no_overheal():
    player = Player(0, 0)
    player.take_damage(5)
    player.heal(100)
    assert player.hp == player.max_hp


def test_use_essence_success():
    player = Player(0, 0)
    player.essence = 3
    assert player.use_essence(1) is True
    assert player.essence == 2


def test_use_essence_fail():
    player = Player(0, 0)
    player.essence = 0
    assert player.use_essence(1) is False
    assert player.essence == 0


def test_attack_power_scales_with_fragments():
    from src.core.global_state import GlobalState
    GlobalState.lore_fragments = set()
    player = Player(0, 0)
    base = player.get_attack_power()

    GlobalState.collect_fragment(0)
    GlobalState.collect_fragment(1)
    assert player.get_attack_power() > base

    GlobalState.lore_fragments = set()


def test_enemy_combat_ai_defend_when_low():
    enemy = Enemy(0, 0, hp=100, damage=10)
    enemy.hp = 10
    player = Player(0, 0)
    actions = [enemy.choose_combat_action(player) for _ in range(50)]
    assert "defend" in actions


def test_enemy_combat_ai_heavy_when_player_low():
    enemy = Enemy(0, 0, hp=100, damage=10)
    player = Player(0, 0)
    player.hp = 5
    actions = [enemy.choose_combat_action(player) for _ in range(20)]
    assert "heavy" in actions
