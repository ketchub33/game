# src/utils/resource_manager.py
import pygame
import os


class ResourceManager:
    _images = {}

    @classmethod
    def get_image(cls, path, size=None):
        if path not in cls._images:
            if os.path.exists(path):
                img = pygame.image.load(path).convert_alpha()
                if size:
                    img = pygame.transform.scale(img, size)
                cls._images[path] = img
            else:
                fallback = pygame.Surface(size if size else (32, 32))
                fallback.fill((255, 0, 255))
                cls._images[path] = fallback
        return cls._images[path]

    @classmethod
    def get_sprite(cls, path, x, y, width, height, scale_size=None):
        sheet = cls.get_image(path)

        if x + width > sheet.get_width() or y + height > sheet.get_height():
            fallback = pygame.Surface((width, height))
            fallback.fill((255, 0, 0))
            return fallback

        sprite = sheet.subsurface(pygame.Rect(x, y, width, height))
        if scale_size:
            sprite = pygame.transform.scale(sprite, scale_size)
        return sprite
