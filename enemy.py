import pygame
import random
import config


class Enemy:
    def __init__(self):
        self.size = random.randint(config.ENEMY_MIN_SIZE, config.ENEMY_MAX_SIZE)
        self.width = self.size
        self.height = self.size
        self.x = random.randint(0, config.SCREEN_WIDTH - self.width)
        self.y = -self.height
        self.speed = random.randint(config.ENEMY_MIN_SPEED, config.ENEMY_MAX_SPEED)
        self.color = config.ENEMY_COLOR
        self.rect = pygame.Rect(self.x, self.y, self.width, self.height)

    def move(self):
        self.y += self.speed
        self.rect.y = self.y

    def draw(self):
        pygame.draw.circle(
            config.screen,
            self.color,
            (self.x + self.width // 2, self.y + self.height // 2),
            self.width // 2
        )
        pygame.draw.circle(
            config.screen,
            (200, 0, 0),
            (self.x + self.width // 2, self.y + self.height // 2),
            self.width // 2 - 3
        )

    def is_off_screen(self):
        return self.y > config.SCREEN_HEIGHT


class EnemyManager:
    def __init__(self):
        self.enemies = []
        self.last_spawn_time = 0

    def spawn_enemy(self, current_time):
        if current_time - self.last_spawn_time > config.ENEMY_SPAWN_INTERVAL:
            self.enemies.append(Enemy())
            self.last_spawn_time = current_time

    def update(self):
        for enemy in self.enemies[:]:
            enemy.move()
            if enemy.is_off_screen():
                self.enemies.remove(enemy)

    def draw(self):
        for enemy in self.enemies:
            enemy.draw()

    def check_collision(self, player_rect):
        for enemy in self.enemies:
            if player_rect.colliderect(enemy.rect):
                return True
        return False
