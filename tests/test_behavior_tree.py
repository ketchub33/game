# tests/test_behavior_tree.py
from src.core.behavior_tree import Selector, Sequence, Condition, Action


def test_sequence_all_success():
    results = []
    seq = Sequence([
        Action(lambda ctx: results.append("a")),
        Action(lambda ctx: results.append("b")),
    ])
    assert seq.tick({}) == "success"
    assert results == ["a", "b"]


def test_sequence_stops_on_failure():
    results = []
    seq = Sequence([
        Condition(lambda ctx: False),
        Action(lambda ctx: results.append("skip")),
    ])
    assert seq.tick({}) == "failure"
    assert results == []


def test_selector_picks_first_success():
    results = []
    sel = Selector([
        Condition(lambda ctx: False),
        Action(lambda ctx: results.append("picked")),
    ])
    assert sel.tick({}) == "success"
    assert results == ["picked"]


def test_selector_all_fail():
    sel = Selector([
        Condition(lambda ctx: False),
        Condition(lambda ctx: False),
    ])
    assert sel.tick({}) == "failure"


def test_condition_true():
    c = Condition(lambda ctx: True)
    assert c.tick({}) == "success"


def test_condition_false():
    c = Condition(lambda ctx: False)
    assert c.tick({}) == "failure"


def test_nested_tree():
    log = []
    tree = Selector([
        Sequence([
            Condition(lambda ctx: ctx.get("angry", False)),
            Action(lambda ctx: log.append("attack")),
        ]),
        Action(lambda ctx: log.append("idle")),
    ])

    tree.tick({"angry": False})
    assert log == ["idle"]

    log.clear()
    tree.tick({"angry": True})
    assert log == ["attack"]
