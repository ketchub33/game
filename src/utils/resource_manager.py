# src/utils/resource_manager.py
import pygame
import os

class ResourceManager:
    _images = {}

    @classmethod
    def get_image(cls, path, size=None):
        # ... (этот метод оставляем как был) ...
        if path not in cls._images:
            if os.path.exists(path):
                img = pygame.image.load(path).convert_alpha()
                if size:
                    img = pygame.transform.scale(img, size)
                cls._images[path] = img
            else:
                print(f"Файл {path} не найден!")
                fallback = pygame.Surface(size if size else (32, 32))
                fallback.fill((255, 0, 255))
                cls._images[path] = fallback
        return cls._images[path]

    @classmethod
    def get_sprite(cls, path, x, y, width, height, scale_size=None):
        """
        Вырезает спрайт из большого тайлсета.
        x, y - координаты левого верхнего угла нужного тайла на картинке.
        width, height - размеры тайла на картинке.
        scale_size - если нужно растянуть/сжать тайл под размер клетки в игре.
        """
        # Сначала загружаем целый лист
        sheet = cls.get_image(path)
        
        # Защита от выхода за границы картинки
        if x + width > sheet.get_width() or y + height > sheet.get_height():
            print(f"ВНИМАНИЕ: Попытка вырезать спрайт за пределами {path}")
            fallback = pygame.Surface((width, height))
            fallback.fill((255, 0, 0)) # Красный квадрат ошибки
            return fallback

        # Вырезаем нужный кусок
        rect = pygame.Rect(x, y, width, height)
        sprite = sheet.subsurface(rect)

        # Масштабируем, если нужно (например, тайл 16x16 делаем 64x64 для экрана)
        if scale_size:
            sprite = pygame.transform.scale(sprite, scale_size)

        return sprite