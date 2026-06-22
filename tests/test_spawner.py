# tests/test_spawner.py
from src.core.spawner import find_spawn_positions


def _open_grid():
    return [
        [1, 1, 1, 1, 1, 1, 1, 1, 1, 1],
        [1, 0, 0, 0, 0, 0, 0, 0, 0, 1],
        [1, 0, 0, 0, 0, 0, 0, 0, 0, 1],
        [1, 0, 0, 0, 0, 0, 0, 0, 0, 1],
        [1, 0, 0, 0, 0, 0, 0, 0, 0, 1],
        [1, 0, 0, 0, 0, 0, 0, 0, 0, 1],
        [1, 0, 0, 0, 0, 0, 0, 0, 0, 1],
        [1, 0, 0, 0, 0, 0, 0, 0, 0, 1],
        [1, 0, 0, 0, 0, 0, 0, 0, 0, 1],
        [1, 1, 1, 1, 1, 1, 1, 1, 1, 1],
    ]


def test_returns_correct_count():
    positions = find_spawn_positions(_open_grid(), 3, (1, 1))
    assert len(positions) == 3


def test_no_walls():
    grid = _open_grid()
    positions = find_spawn_positions(grid, 5, (1, 1))
    for x, y in positions:
        assert grid[y][x] != 1


def test_all_reachable():
    from src.core.pathfinding import astar
    grid = _open_grid()
    start = (1, 1)
    positions = find_spawn_positions(grid, 5, start)
    for pos in positions:
        path = astar(grid, start, pos)
        assert len(path) > 0


def test_min_distance_from_start():
    positions = find_spawn_positions(_open_grid(), 3, (1, 1), min_dist=4)
    for x, y in positions:
        assert abs(x - 1) + abs(y - 1) >= 4


def test_enemies_spread_apart():
    positions = find_spawn_positions(_open_grid(), 4, (1, 1))
    for i in range(len(positions)):
        for j in range(i + 1, len(positions)):
            dist = abs(positions[i][0] - positions[j][0]) + abs(positions[i][1] - positions[j][1])
            assert dist >= 3


def test_blocked_map_returns_fewer():
    grid = [
        [1, 1, 1],
        [1, 0, 1],
        [1, 1, 1],
    ]
    positions = find_spawn_positions(grid, 5, (1, 1), min_dist=0)
    assert len(positions) <= 1
