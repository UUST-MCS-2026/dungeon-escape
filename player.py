
import pygame


class Player:
    def __init__(self, x, y, size=26, speed=4):
        # Область столкновений персонажа
        self.rect = pygame.Rect(x, y, size, size)

        self.speed = speed
        self.health = 100
        self.score = 0

        # Загрузка изображения персонажа
        self.image = pygame.image.load(
            "assets/player/hero_idle.png"
        ).convert_alpha()

        # Размер игрового спрайта
        self.image = pygame.transform.scale(
            self.image,
            (40, 60)
        )

    def move(self, dx, dy, walls):
        # Движение по горизонтали
        self.rect.x += dx * self.speed

        for wall in walls:
            if self.rect.colliderect(wall):
                if dx > 0:
                    self.rect.right = wall.left
                elif dx < 0:
                    self.rect.left = wall.right

        # Движение по вертикали
        self.rect.y += dy * self.speed

        for wall in walls:
            if self.rect.colliderect(wall):
                if dy > 0:
                    self.rect.bottom = wall.top
                elif dy < 0:
                    self.rect.top = wall.bottom

    def draw(self, screen):
        # Рисуем персонажа, привязывая его к области столкновений
        sprite_rect = self.image.get_rect(
            midbottom=self.rect.midbottom
        )

        screen.blit(self.image, sprite_rect)
