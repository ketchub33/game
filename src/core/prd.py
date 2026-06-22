# src/core/prd.py
# Pseudo-Random Distribution (PRD).
# Вместо обычного random, PRD гарантирует что события происходят
# более равномерно. Шанс растёт с каждой неудачей и сбрасывается при успехе.


class PRD:
    def __init__(self, base_chance):
        self.base_chance = base_chance
        self.current_chance = base_chance
        self.fail_count = 0

    def roll(self):
        import random
        if random.random() < self.current_chance:
            self.fail_count = 0
            self.current_chance = self.base_chance
            return True
        else:
            self.fail_count = self.fail_count + 1
            self.current_chance = self.base_chance * (self.fail_count + 1)
            if self.current_chance > 1.0:
                self.current_chance = 1.0
            return False

    def reset(self):
        self.fail_count = 0
        self.current_chance = self.base_chance
