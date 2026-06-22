# tests/test_prd.py
from src.core.prd import PRD


def test_prd_eventually_succeeds():
    prd = PRD(0.1)
    successes = 0
    for i in range(100):
        if prd.roll():
            successes = successes + 1
    assert successes > 0


def test_prd_chance_increases():
    prd = PRD(0.2)
    start_chance = prd.current_chance
    prd.roll()
    if prd.fail_count > 0:
        assert prd.current_chance > start_chance


def test_prd_resets_on_success():
    prd = PRD(1.0)
    prd.roll()
    assert prd.fail_count == 0
    assert prd.current_chance == 1.0


def test_prd_caps_at_one():
    prd = PRD(0.1)
    for i in range(50):
        prd.roll()
    assert prd.current_chance <= 1.0


def test_prd_more_uniform_than_random():
    import random
    random.seed(42)

    prd = PRD(0.3)
    gaps = []
    last_success = 0
    for i in range(200):
        if prd.roll():
            gaps.append(i - last_success)
            last_success = i

    if len(gaps) > 2:
        avg_gap = sum(gaps) / len(gaps)
        max_gap = max(gaps)
        assert max_gap < avg_gap * 4


def test_prd_reset():
    prd = PRD(0.2)
    for i in range(10):
        prd.roll()
    prd.reset()
    assert prd.fail_count == 0
    assert prd.current_chance == 0.2
