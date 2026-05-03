import pygame
import random
import config
import math


class Enemy:
    def __init__(self, enemy_type=config.ENEMY_TYPE_STRAIGHT, min_speed=None, max_speed=None):
        self.type = enemy_type
        
        self.size = random.randint(config.ENEMY_MIN_SIZE, config.ENEMY_MAX_SIZE)
        self.width = self.size
        self.height = self.size
        self.x = random.randint(0, config.SCREEN_WIDTH - self.width)
        self.y = -self.height
        
        if min_speed is None:
            min_speed = config.ENEMY_MIN_SPEED
        if max_speed is None:
            max_speed = config.ENEMY_MAX_SPEED
            
        self.base_speed = random.randint(min_speed, max_speed)
        self.speed_y = self.base_speed
        self.speed_x = 0
        
        self.color = self._get_type_color()
        self.rect = pygame.Rect(self.x, self.y, self.width, self.height)
        
        self.random_timer = 0
        self.player_target = None
        
    def _get_type_color(self):
        if self.type == config.ENEMY_TYPE_TRACKING:
            return (255, 140, 0)
        elif self.type == config.ENEMY_TYPE_RANDOM:
            return (148, 0, 211)
        else:
            return config.ENEMY_COLOR
    
    def set_player_target(self, player_rect):
        self.player_target = player_rect
    
    def move(self, slow_multiplier=1.0):
        actual_speed_y = self.speed_y * slow_multiplier
        actual_speed_x = self.speed_x * slow_multiplier
        
        if self.type == config.ENEMY_TYPE_STRAIGHT:
            self.y += actual_speed_y
            self.rect.y = self.y
            
        elif self.type == config.ENEMY_TYPE_TRACKING:
            if self.player_target:
                target_x = self.player_target.x + self.player_target.width // 2
                enemy_center_x = self.x + self.width // 2
                
                dx = target_x - enemy_center_x
                distance = abs(dx)
                
                if distance > 2:
                    tracking_speed = min(config.ENEMY_TRACKING_SPEED, self.base_speed)
                    if dx > 0:
                        self.x += tracking_speed * slow_multiplier
                    else:
                        self.x -= tracking_speed * slow_multiplier
                        
            self.y += actual_speed_y
            self.rect.x = self.x
            self.rect.y = self.y
            
        elif self.type == config.ENEMY_TYPE_RANDOM:
            self.random_timer += 1
            
            if self.random_timer >= config.ENEMY_RANDOM_CHANGE_INTERVAL:
                self.random_timer = 0
                angle = random.uniform(math.pi / 4, 3 * math.pi / 4)
                self.speed_x = math.cos(angle) * self.base_speed
                self.speed_y = abs(math.sin(angle) * self.base_speed)
                
            self.x += actual_speed_x
            self.y += actual_speed_y
            
            if self.x < 0 or self.x > config.SCREEN_WIDTH - self.width:
                self.speed_x = -self.speed_x
                self.x = max(0, min(config.SCREEN_WIDTH - self.width, self.x))
                
            self.rect.x = self.x
            self.rect.y = self.y
            
        else:
            self.y += actual_speed_y
            self.rect.y = self.y
    
    def draw(self, animation_scale=1.0):
        center_x = self.x + self.width // 2
        center_y = self.y + self.height // 2
        radius = int(self.width // 2 * animation_scale)
        
        pygame.draw.circle(
            config.screen,
            self.color,
            (center_x, center_y),
            radius
        )
        
        inner_color = tuple(max(0, c - 55) for c in self.color)
        pygame.draw.circle(
            config.screen,
            inner_color,
            (center_x, center_y),
            max(1, radius - 3)
        )
        
    def is_off_screen(self):
        return self.y > config.SCREEN_HEIGHT


class EnemyManager:
    def __init__(self, level_manager=None):
        self.enemies = []
        self.last_spawn_time = 0
        self.level_manager = level_manager
        self.slow_multiplier = 1.0
        self.animation_scale = 1.0
        self.animation_direction = 1
        
    def set_level_manager(self, level_manager):
        self.level_manager = level_manager
        
    def spawn_enemy(self, current_time, player_rect=None):
        spawn_interval = config.ENEMY_SPAWN_INTERVAL
        
        if self.level_manager:
            spawn_interval = self.level_manager.get_spawn_interval()
            min_speed, max_speed = self.level_manager.get_enemy_speed_range()
            enemy_type = self.level_manager.select_enemy_type()
        else:
            min_speed, max_speed = config.ENEMY_MIN_SPEED, config.ENEMY_MAX_SPEED
            enemy_type = config.ENEMY_TYPE_STRAIGHT
        
        if current_time - self.last_spawn_time > spawn_interval:
            enemy = Enemy(enemy_type, min_speed, max_speed)
            if player_rect and enemy_type == config.ENEMY_TYPE_TRACKING:
                enemy.set_player_target(player_rect)
            self.enemies.append(enemy)
            self.last_spawn_time = current_time
            
    def update(self, player_rect=None):
        for enemy in self.enemies[:]:
            if player_rect and enemy.type == config.ENEMY_TYPE_TRACKING:
                enemy.set_player_target(player_rect)
            enemy.move(self.slow_multiplier)
            if enemy.is_off_screen():
                self.enemies.remove(enemy)
                
        self.animation_scale += config.ANIMATION_PULSE_SPEED * self.animation_direction
        if self.animation_scale > 1.05 or self.animation_scale < 0.95:
            self.animation_direction = -self.animation_direction
                
    def draw(self):
        for enemy in self.enemies:
            enemy.draw(self.animation_scale)
            
    def check_collision(self, player_rect):
        for enemy in self.enemies:
            if player_rect.colliderect(enemy.rect):
                return True
        return False
        
    def set_slow_multiplier(self, multiplier):
        self.slow_multiplier = multiplier
        
    def get_slow_multiplier(self):
        return self.slow_multiplier
