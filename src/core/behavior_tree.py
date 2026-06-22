# src/core/behavior_tree.py
# Дерево поведений (Behavior Tree) для AI врагов.
# Каждый узел возвращает "success", "failure" или "running".


class Node:
    def tick(self, context):
        return "failure"


class Sequence(Node):
    """Выполняет детей по порядку. Если один вернул failure — вся последовательность failure."""
    def __init__(self, children):
        self.children = children

    def tick(self, context):
        for child in self.children:
            result = child.tick(context)
            if result != "success":
                return result
        return "success"


class Selector(Node):
    """Пробует детей по порядку. Первый success — весь селектор success."""
    def __init__(self, children):
        self.children = children

    def tick(self, context):
        for child in self.children:
            result = child.tick(context)
            if result != "failure":
                return result
        return "failure"


class Condition(Node):
    """Проверяет условие. success если True, failure если False."""
    def __init__(self, check_func):
        self.check_func = check_func

    def tick(self, context):
        if self.check_func(context):
            return "success"
        return "failure"


class Action(Node):
    """Выполняет действие. Всегда возвращает success."""
    def __init__(self, action_func):
        self.action_func = action_func

    def tick(self, context):
        self.action_func(context)
        return "success"
