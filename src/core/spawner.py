# src/core/spawner.py
import random
from src.core.pathfinding import astar


def find_spawn_positions(grid, count, start, min_dist=4, max_attempts=200):
    height = len(grid)
    width = len(grid[0])
    sx = start[0]
    sy = start[1]

    # Собираем все свободные клетки достаточно далеко от старта
    floor_cells = []
    for y in range(height):
        for x in range(width):
            if grid[y][x] != 1:
                dist = abs(x - sx) + abs(y - sy)
                if dist >= min_dist:
                    floor_cells.append((x, y))

    chosen = []
    attempts = 0

    while len(chosen) < count and attempts < max_attempts:
        if len(floor_cells) == 0:
            break

        pos = random.choice(floor_cells)
        attempts = attempts + 1

        # Проверяем что не слишком близко к уже выбранным
        too_close = False
        for c in chosen:
            dist = abs(pos[0] - c[0]) + abs(pos[1] - c[1])
            if dist < 3:
                too_close = True
                break

        if too_close:
            continue

        # Проверяем что позиция достижима от старта
        path = astar(grid, start, pos)
        if len(path) == 0:
            continue

        chosen.append(pos)

    return chosen
