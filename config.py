import pygame

SCREEN_WIDTH = 800
SCREEN_HEIGHT = 600
FPS = 60

PLAYER_SIZE = 40
PLAYER_SPEED = 5
PLAYER_COLOR = (0, 255, 0)
PLAYER_INVINCIBLE_COLOR = (255, 215, 0)

ENEMY_MIN_SIZE = 20
ENEMY_MAX_SIZE = 40
ENEMY_MIN_SPEED = 2
ENEMY_MAX_SPEED = 5
ENEMY_COLOR = (255, 0, 0)

ENEMY_TYPE_STRAIGHT = "straight"
ENEMY_TYPE_TRACKING = "tracking"
ENEMY_TYPE_RANDOM = "random"
ENEMY_TRACKING_SPEED = 3
ENEMY_RANDOM_CHANGE_INTERVAL = 60

BG_COLOR = (30, 30, 30)
TEXT_COLOR = (255, 255, 255)

ENEMY_SPAWN_INTERVAL = 1000

GAME_STATE_START = "START"
GAME_STATE_RUNNING = "RUNNING"
GAME_STATE_PAUSE = "PAUSE"
GAME_STATE_GAME_OVER = "GAME_OVER"

POWERUP_SIZE = 30
POWERUP_SPEED = 2
POWERUP_SPAWN_INTERVAL = 8000
POWERUP_DURATION = 5000
POWERUP_INVINCIBLE_COLOR = (255, 215, 0)
POWERUP_SLOW_COLOR = (0, 191, 255)
POWERUP_SCORE_COLOR = (255, 105, 180)
POWERUP_TYPE_INVINCIBLE = "invincible"
POWERUP_TYPE_SLOW = "slow"
POWERUP_TYPE_SCORE = "score"
SCORE_MULTIPLIER = 2

LEVEL_THRESHOLD_TIME = [0, 15, 30, 50, 75]
LEVEL_THRESHOLD_SCORE = [0, 100, 300, 600, 1000]

LEVEL_DATA = [
    {
        "level": 1,
        "name": "入门",
        "enemy_spawn_interval": 1200,
        "enemy_min_speed": 2,
        "enemy_max_speed": 4,
        "enemy_types": {ENEMY_TYPE_STRAIGHT: 1.0, ENEMY_TYPE_TRACKING: 0.0, ENEMY_TYPE_RANDOM: 0.0},
        "color": (100, 200, 100)
    },
    {
        "level": 2,
        "name": "进阶",
        "enemy_spawn_interval": 1000,
        "enemy_min_speed": 3,
        "enemy_max_speed": 5,
        "enemy_types": {ENEMY_TYPE_STRAIGHT: 0.7, ENEMY_TYPE_TRACKING: 0.2, ENEMY_TYPE_RANDOM: 0.1},
        "color": (200, 200, 100)
    },
    {
        "level": 3,
        "name": "困难",
        "enemy_spawn_interval": 800,
        "enemy_min_speed": 4,
        "enemy_max_speed": 6,
        "enemy_types": {ENEMY_TYPE_STRAIGHT: 0.5, ENEMY_TYPE_TRACKING: 0.3, ENEMY_TYPE_RANDOM: 0.2},
        "color": (200, 150, 100)
    },
    {
        "level": 4,
        "name": "噩梦",
        "enemy_spawn_interval": 600,
        "enemy_min_speed": 5,
        "enemy_max_speed": 8,
        "enemy_types": {ENEMY_TYPE_STRAIGHT: 0.3, ENEMY_TYPE_TRACKING: 0.4, ENEMY_TYPE_RANDOM: 0.3},
        "color": (200, 100, 100)
    },
    {
        "level": 5,
        "name": "地狱",
        "enemy_spawn_interval": 500,
        "enemy_min_speed": 6,
        "enemy_max_speed": 10,
        "enemy_types": {ENEMY_TYPE_STRAIGHT: 0.2, ENEMY_TYPE_TRACKING: 0.4, ENEMY_TYPE_RANDOM: 0.4},
        "color": (255, 50, 50)
    }
]

ANIMATION_BLINK_SPEED = 5
ANIMATION_SCALE_SPEED = 0.05
ANIMATION_PULSE_SPEED = 0.02

BG_SCROLL_SPEED = 1
BG_GRADIENT_SPEED = 0.5

DATA_FILE = "game_data.json"

UI_BUTTON_COLOR = (50, 150, 250)
UI_BUTTON_HOVER_COLOR = (80, 180, 255)
UI_BUTTON_TEXT_COLOR = (255, 255, 255)
UI_TITLE_COLOR = (0, 255, 255)
UI_HIGHLIGHT_COLOR = (255, 215, 0)

pygame.init()
screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
pygame.display.set_caption("Dodge Pulse - 躲避脉冲")
clock = pygame.time.Clock()
