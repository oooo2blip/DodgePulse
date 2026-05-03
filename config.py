import pygame

SCREEN_WIDTH = 800
SCREEN_HEIGHT = 600
FPS = 60

PLAYER_SIZE = 40
PLAYER_SPEED = 5
PLAYER_COLOR = (0, 255, 0)

ENEMY_MIN_SIZE = 20
ENEMY_MAX_SIZE = 40
ENEMY_MIN_SPEED = 2
ENEMY_MAX_SPEED = 5
ENEMY_COLOR = (255, 0, 0)

BG_COLOR = (30, 30, 30)
TEXT_COLOR = (255, 255, 255)

ENEMY_SPAWN_INTERVAL = 1000

pygame.init()
screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
pygame.display.set_caption("Dodge Pulse - 躲避脉冲")
clock = pygame.time.Clock()
