# Упрощенный класс игрока для теста
class Player:
    def __init__(self, hp, defense):
        self.hp = hp
        self.defense = defense

    def take_damage(self, amount):
        actual_damage = max(0, amount - self.defense)
        self.hp -= actual_damage

# Сам тест (функция тоже должна начинаться с test_)
def test_player_damage_calculation():
    hero = Player(hp=100, defense=5)
    hero.take_damage(20) # Урон 20, защита 5 -> должно отняться 15 HP
    
    assert hero.hp == 85 # Проверка: если 85, тест пройден
