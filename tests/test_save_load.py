# tests/test_save_load.py
import os
import src.core.global_state as gs
from src.core.global_state import GlobalState

TEST_SAVE = "test_save_tmp.json"
_ORIG_PATH = gs.SAVE_PATH


def setup_function():
    GlobalState.reset()
    gs.SAVE_PATH = TEST_SAVE


def teardown_function():
    gs.SAVE_PATH = _ORIG_PATH
    if os.path.exists(TEST_SAVE):
        os.remove(TEST_SAVE)


def test_save_creates_file():
    GlobalState.save()
    assert os.path.exists(TEST_SAVE)


def test_save_and_load_fragments():
    GlobalState.collect_fragment(0)
    GlobalState.collect_fragment(3)
    GlobalState.save()

    GlobalState.reset()
    assert len(GlobalState.lore_fragments) == 0

    GlobalState.load()
    assert GlobalState.lore_fragments == {0, 3}


def test_save_and_load_player_stats():
    GlobalState.player_hp = 42
    GlobalState.player_essence = 7
    GlobalState.save()

    GlobalState.reset()
    GlobalState.load()
    assert GlobalState.player_hp == 42
    assert GlobalState.player_essence == 7


def test_save_and_load_switches():
    GlobalState.set_switch("quest_done", True)
    GlobalState.save()

    GlobalState.reset()
    assert GlobalState.get_switch("quest_done") is False

    GlobalState.load()
    assert GlobalState.get_switch("quest_done") is True


def test_has_save():
    assert not GlobalState.has_save()
    GlobalState.save()
    assert GlobalState.has_save()


def test_reset_clears_state():
    GlobalState.collect_fragment(1)
    GlobalState.set_switch("test", True)
    GlobalState.player_hp = 50

    GlobalState.reset()
    assert len(GlobalState.lore_fragments) == 0
    assert GlobalState.get_switch("test") is False
    assert GlobalState.player_hp == 100


def test_load_missing_file():
    result = GlobalState.load()
    assert result is False
