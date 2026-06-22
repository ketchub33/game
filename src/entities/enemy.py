# src/entities/enemy.py
import random
from src.entities.entity import Entity
from src.core.pathfinding import astar
from src.core.prd import PRD
from src.core.behavior_tree import Selector, Sequence, Condition, Action


class Enemy(Entity):
    COLOR = (150, 40, 200)

    AGGRO_RANGE = 5
    LEASH_RANGE = 8
    PATROL_RANGE = 3
    PATROL_INTERVAL = 1.2
    CHASE_INTERVAL = 0.4

    LORE_FRAGMENTS = {
        0: "...ты пришел, дитя нашего пепла. В твоих жилах горит та самая кровь, "
           "которую они так отчаянно пытались выжечь и забыть...",
        1: "...взгляни на эту чистую, сытую Люмину - это лишь сухая корка на гниющей "
           "ране. А под ней, в глубокой Утробе, Палач захлебывается собственной виной...",
        2: "...ваш генерал распял свое тело на нашей Изначальной Матери, сокрушив "
           "свой разум ради этой фальшивой тишины наверху...",
        3: "...но его костяной крест трещит, его нимб гаснет, и багровые слезы "
           "эссенции больше не способны удерживать нас в клетке...",
        4: "...мы кричим не от ярости, а от спазмов скорого перерождения, Сын. "
           "Стены рушатся. Помоги нам содрать эту фальшивую кожу с земли.",
        5: "...под гаражами лежит Утроба — живая плоть земли, которую Палач "
           "пригвоздил к костяному кресту, чтобы Люмина могла спать спокойно...",
        6: "...мы были хранителями Матери, а он назвал нас болезнью. Его солдаты "
           "залили наши корни бетоном и назвали это фундаментом...",
        7: "...Палач не злодей — он жертва собственного решения. Распял себя "
           "вместе с нами, чтобы удержать барьер между мирами...",
        8: "...эссенция — это не ресурс. Это кровь Матери. Каждая капля, "
           "которую ты пьёшь — это её крик, застывший в жидком пурпуре...",
        9: "...когда последняя стена рухнет, Люмина и Эдем сольются. "
           "Не будет верха и низа. Только правда. Только пепел и корни.",
    }

    def __init__(self, grid_x, grid_y, fragment_id=0, hp=40, damage=12, name="Замученная душа"):
        super().__init__(grid_x, grid_y, self.COLOR, max_hp=hp)
        self.name = name
        self.damage = damage
        self.fragment_id = fragment_id % len(self.LORE_FRAGMENTS)
        self.spawn_x = grid_x
        self.spawn_y = grid_y
        self.move_timer = 0.0

        self.defend_prd = PRD(0.3)
        self.heavy_prd = PRD(0.4)

        self.behavior_tree = self.build_behavior_tree()

    def get_dist(self, x, y):
        return abs(self.grid_x - x) + abs(self.grid_y - y)

    def build_behavior_tree(self):
        return Selector([
            # Ветка 1: игрок рядом — преследовать
            Sequence([
                Condition(self.check_player_near),
                Action(self.act_chase),
            ]),
            # Ветка 2: далеко от спавна — вернуться
            Sequence([
                Condition(self.check_far_from_spawn),
                Action(self.act_return),
            ]),
            # Ветка 3: по умолчанию — патрулировать
            Action(self.act_patrol),
        ])

    def check_player_near(self, context):
        player = context["player"]
        dist = self.get_dist(player.grid_x, player.grid_y)
        return dist <= self.AGGRO_RANGE

    def check_far_from_spawn(self, context):
        dist = self.get_dist(self.spawn_x, self.spawn_y)
        return dist > self.PATROL_RANGE

    def act_chase(self, context):
        player = context["player"]
        game_map = context["game_map"]
        path = astar(game_map.grid, (self.grid_x, self.grid_y), (player.grid_x, player.grid_y))
        if path:
            nx = path[0][0]
            ny = path[0][1]
            self.move(nx - self.grid_x, ny - self.grid_y, game_map)

    def act_return(self, context):
        game_map = context["game_map"]
        path = astar(game_map.grid, (self.grid_x, self.grid_y), (self.spawn_x, self.spawn_y))
        if path:
            nx = path[0][0]
            ny = path[0][1]
            self.move(nx - self.grid_x, ny - self.grid_y, game_map)

    def act_patrol(self, context):
        game_map = context["game_map"]
        dirs = [(0, 1), (0, -1), (1, 0), (-1, 0)]
        random.shuffle(dirs)
        for d in dirs:
            nx = self.grid_x + d[0]
            ny = self.grid_y + d[1]
            dist_from_spawn = abs(nx - self.spawn_x) + abs(ny - self.spawn_y)
            if dist_from_spawn <= self.PATROL_RANGE:
                if not game_map.is_wall(nx, ny):
                    self.move(d[0], d[1], game_map)
                    return

    def update_ai(self, dt, player, game_map):
        self.update(dt)
        if self.is_moving:
            return

        # Скорость зависит от расстояния до игрока
        dist = self.get_dist(player.grid_x, player.grid_y)
        if dist <= self.AGGRO_RANGE:
            interval = self.CHASE_INTERVAL
        else:
            interval = self.PATROL_INTERVAL

        self.move_timer = self.move_timer + dt
        if self.move_timer < interval:
            return
        self.move_timer = 0.0

        context = {"player": player, "game_map": game_map}
        self.behavior_tree.tick(context)

    def choose_combat_action(self, player):
        hp_ratio = self.hp / self.max_hp
        player_ratio = player.hp / player.max_hp

        if hp_ratio < 0.3 and self.defend_prd.roll():
            return "defend"
        if player_ratio < 0.25 and self.heavy_prd.roll():
            return "heavy"
        return "attack"
