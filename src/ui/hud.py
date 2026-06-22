# src/ui/hud.py
import pygame
from src.entities.enemy import Enemy
from src.core.global_state import GlobalState
import src.config as config

pygame.font.init()
hud_font = pygame.font.SysFont("Courier New", 18, bold=True)
radio_font = pygame.font.SysFont("Courier New", 17, bold=True)


def draw_hud(surface, player, world_mode=""):
    bar_w = 200
    bar_h = 18
    bx = 20
    by = config.SCREEN_HEIGHT - 36

    ratio = player.hp / player.max_hp
    if ratio < 0:
        ratio = 0
    if ratio > 1:
        ratio = 1

    pygame.draw.rect(surface, config.COLOR_HP_BG, (bx, by, bar_w, bar_h), border_radius=4)
    pygame.draw.rect(surface, config.COLOR_HP_FILL, (bx, by, int(bar_w * ratio), bar_h), border_radius=4)
    pygame.draw.rect(surface, config.COLOR_UI_WHITE, (bx, by, bar_w, bar_h), 2, border_radius=4)

    hp_text = hud_font.render("HP " + str(player.hp) + "/" + str(player.max_hp), True, config.COLOR_UI_TEXT)
    surface.blit(hp_text, (bx, by - 22))

    rx = bx + bar_w + 24

    if world_mode == "eden":
        toggle = "   [T] → Люмина"
    elif world_mode == "lumina":
        toggle = "   [T] → Эдем"
    else:
        toggle = ""

    ess_text = hud_font.render("Эссенция: " + str(player.essence) + toggle, True, config.COLOR_ESSENCE)
    surface.blit(ess_text, (rx, by))

    total = len(Enemy.LORE_FRAGMENTS)
    collected = len(GlobalState.lore_fragments)
    cass_text = hud_font.render("Кассеты: " + str(collected) + "/" + str(total), True, config.COLOR_UI_GOLD)
    surface.blit(cass_text, (rx, by - 22))


def draw_npc_hint(surface, label):
    hint = hud_font.render(label, True, config.COLOR_UI_HINT)
    x = config.SCREEN_WIDTH // 2 - hint.get_width() // 2
    surface.blit(hint, (x, 14))


def draw_radio(surface, player, enemies, radio_hint, radio_timer):
    if radio_timer > 0:
        line = radio_hint
        color = (180, 220, 255)
    else:
        hp_ratio = player.hp / player.max_hp
        alive = len(enemies)

        if hp_ratio < 0.3:
            line = "Друн: Твой пульс скачет! Немедленно возвращайся!"
            color = (255, 80, 80)
        elif alive == 0:
            line = "Друн: Чисто. Выходи, пока не накрыло."
            color = (100, 255, 150)
        elif alive >= 2:
            line = "Друн: Вижу два сигнала рядом с тобой. Осторожно."
            color = (255, 200, 80)
        else:
            line = "Друн: Пульс стабильный. Не задерживайся."
            color = (180, 140, 255)

    text = radio_font.render("[РАЦИЯ] " + line, True, color)
    x = config.SCREEN_WIDTH // 2 - text.get_width() // 2
    bg = pygame.Rect(x - 8, 10, text.get_width() + 16, text.get_height() + 8)
    pygame.draw.rect(surface, config.COLOR_BOX_SHADOW, bg, border_radius=6)
    pygame.draw.rect(surface, color, bg, 1, border_radius=6)
    surface.blit(text, (x, 14))
