# src/core/pathfinding.py


def astar(grid, start, goal):
    sx = start[0]
    sy = start[1]
    gx = goal[0]
    gy = goal[1]
    height = len(grid)
    width = len(grid[0])

    # Если цель за границей или в стене — пути нет
    if gx < 0 or gx >= width or gy < 0 or gy >= height:
        return []
    if grid[gy][gx] == 1:
        return []

    open_set = [(0, sx, sy)]
    came_from = {}
    g_score = {}
    g_score[(sx, sy)] = 0

    while len(open_set) > 0:
        open_set.sort()
        best = open_set.pop(0)
        cx = best[1]
        cy = best[2]

        # Дошли до цели — собираем путь обратно
        if cx == gx and cy == gy:
            path = []
            while cx != sx or cy != sy:
                path.append((cx, cy))
                prev = came_from[(cx, cy)]
                cx = prev[0]
                cy = prev[1]
            path.reverse()
            return path

        # Проверяем 4 соседних клетки
        neighbors = [(0, 1), (0, -1), (1, 0), (-1, 0)]
        for direction in neighbors:
            nx = cx + direction[0]
            ny = cy + direction[1]

            if nx < 0 or nx >= width or ny < 0 or ny >= height:
                continue
            if grid[ny][nx] == 1:
                continue

            new_cost = g_score[(cx, cy)] + 1
            old_cost = g_score.get((nx, ny), float('inf'))

            if new_cost < old_cost:
                g_score[(nx, ny)] = new_cost
                # Эвристика — манхэттенское расстояние до цели
                priority = new_cost + abs(nx - gx) + abs(ny - gy)
                came_from[(nx, ny)] = (cx, cy)
                open_set.append((priority, nx, ny))

    return []
