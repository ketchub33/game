# src/core/global_state.py
import json
import os

SAVE_PATH = "save.json"


class GlobalState:
    lore_fragments = set()
    switches = {}
    player_hp = 100
    player_essence = 3

    @classmethod
    def collect_fragment(cls, fragment_id):
        if fragment_id in cls.lore_fragments:
            return False
        cls.lore_fragments.add(fragment_id)
        return True

    @classmethod
    def set_switch(cls, key, value=True):
        cls.switches[key] = value

    @classmethod
    def get_switch(cls, key):
        return cls.switches.get(key, False)

    @classmethod
    def has_save(cls):
        return os.path.exists(SAVE_PATH)

    @classmethod
    def reset(cls):
        cls.lore_fragments = set()
        cls.switches = {}
        cls.player_hp = 100
        cls.player_essence = 3

    @classmethod
    def save(cls, player=None):
        if player:
            cls.player_hp = player.hp
            cls.player_essence = player.essence
        data = {
            "lore_fragments": list(cls.lore_fragments),
            "switches": cls.switches,
            "player_hp": cls.player_hp,
            "player_essence": cls.player_essence,
        }
        with open(SAVE_PATH, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)

    @classmethod
    def load(cls):
        if not os.path.exists(SAVE_PATH):
            return False
        with open(SAVE_PATH, "r", encoding="utf-8") as f:
            data = json.load(f)
        cls.lore_fragments = set(data.get("lore_fragments", []))
        cls.switches = data.get("switches", {})
        cls.player_hp = data.get("player_hp", 100)
        cls.player_essence = data.get("player_essence", 3)
        return True
