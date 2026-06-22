# tests/test_pathfinding.py
from src.core.pathfinding import astar


def test_straight_path():
    grid = [
        [0, 0, 0, 0, 0],
        [0, 0, 0, 0, 0],
        [0, 0, 0, 0, 0],
    ]
    path = astar(grid, (0, 0), (4, 0))
    assert path == [(1, 0), (2, 0), (3, 0), (4, 0)]


def test_path_around_wall():
    grid = [
        [0, 0, 0],
        [0, 1, 0],
        [0, 0, 0],
    ]
    path = astar(grid, (0, 0), (2, 0))
    assert len(path) > 0
    assert path[-1] == (2, 0)
    for x, y in path:
        assert grid[y][x] != 1


def test_no_path():
    grid = [
        [0, 1, 0],
        [0, 1, 0],
        [0, 1, 0],
    ]
    path = astar(grid, (0, 0), (2, 0))
    assert path == []


def test_goal_is_wall():
    grid = [
        [0, 0, 0],
        [0, 1, 0],
        [0, 0, 0],
    ]
    path = astar(grid, (0, 0), (1, 1))
    assert path == []


def test_start_equals_goal():
    grid = [
        [0, 0],
        [0, 0],
    ]
    path = astar(grid, (0, 0), (0, 0))
    assert path == []


def test_maze():
    grid = [
        [1, 1, 1, 1, 1],
        [1, 0, 0, 0, 1],
        [1, 0, 1, 0, 1],
        [1, 0, 0, 0, 1],
        [1, 1, 1, 1, 1],
    ]
    path = astar(grid, (1, 1), (3, 3))
    assert len(path) == 4
    assert path[-1] == (3, 3)


def test_goal_out_of_bounds():
    grid = [[0, 0], [0, 0]]
    assert astar(grid, (0, 0), (5, 5)) == []
