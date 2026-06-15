# config.py
SCREEN_WIDTH = 800
SCREEN_HEIGHT = 600
FPS = 60
TILE_SIZE = 40  # Размер одной клетки в пикселях

# Цвета (RGB)
COLOR_BG = (30, 30, 40)
COLOR_WALL = (70, 70, 80)
COLOR_GRASS = (40, 120, 60)
COLOR_PLAYER = (240, 80, 80)

#Цвет ГГ в измерении Эдем (пурпурные вены пробудившейся крови)
COLOR_PLAYER_EDEN = (190, 70, 230)

# Эссенция (ресурс для "пробирки" / перехода в Эдем)
COLOR_ESSENCE = (220, 30, 90)

# UI 
COLOR_UI_TEXT = (230, 230, 230)
COLOR_UI_GOLD = (230, 200, 80)
COLOR_HP_BG = (60, 20, 30)
COLOR_HP_FILL = (210, 60, 90)
COLOR_HP_FILL_ENEMY = (130, 60, 200)

# Механика Трипа
TRIP_DURATION = 60.0

# Боевая система 
PLAYER_MAX_HP = 100
# зубочистка в Люмине / "Готический кинжал" в Эдеме
PLAYER_BASE_ATTACK = 18
# За каждый собранный фрагмент лора пробудившаяся кровь
# даёт небольшой бонус к урону кинжала
PLAYER_ATTACK_PER_FRAGMENT = 3

# Урон, который наносит "рассинхрон" (принудительный выход из Эдема по таймеру)
DESYNC_DAMAGE = 15
