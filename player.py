import pygame
import config


class Player:
    def __init__(self):
        self.width = config.PLAYER_SIZE
        self.height = config.PLAYER_SIZE
        self.x = config.SCREEN_WIDTH // 2 - self.width // 2
        self.y = config.SCREEN_HEIGHT - self.height - 20
        self.speed = config.PLAYER_SPEED
        self.color = config.PLAYER_COLOR
        self.rect = pygame.Rect(self.x, self.y, self.width, self.height)

    def move(self, keys):
        if keys[pygame.K_LEFT] and self.x > 0:
            self.x -= self.speed
        if keys[pygame.K_RIGHT] and self.x < config.SCREEN_WIDTH - self.width:
            self.x += self.speed
        if keys[pygame.K_UP] and self.y > 0:
            self.y -= self.speed
        if keys[pygame.K_DOWN] and self.y < config.SCREEN_HEIGHT - self.height:
            self.y += self.speed
        self.rect.x = self.x
        self.rect.y = self.y

    def draw(self):
        pygame.draw.rect(config.screen, self.color, self.rect)
        pygame.draw.rect(config.screen, (0, 200, 0), self.rect.inflate(-4, -4))
