import pygame
import random
import config


class PowerUp:
    def __init__(self, powerup_type=None):
        if powerup_type is None:
            types = [
                config.POWERUP_TYPE_INVINCIBLE,
                config.POWERUP_TYPE_SLOW,
                config.POWERUP_TYPE_SCORE
            ]
            powerup_type = random.choice(types)
            
        self.type = powerup_type
        self.size = config.POWERUP_SIZE
        self.width = self.size
        self.height = self.size
        
        self.x = random.randint(0, config.SCREEN_WIDTH - self.width)
        self.y = -self.height
        
        self.speed = config.POWERUP_SPEED
        self.color = self._get_type_color()
        self.rect = pygame.Rect(self.x, self.y, self.width, self.height)
        
        self.animation_angle = 0
        self.animation_scale = 1.0
        self.animation_direction = 1
        
    def _get_type_color(self):
        if self.type == config.POWERUP_TYPE_INVINCIBLE:
            return config.POWERUP_INVINCIBLE_COLOR
        elif self.type == config.POWERUP_TYPE_SLOW:
            return config.POWERUP_SLOW_COLOR
        elif self.type == config.POWERUP_TYPE_SCORE:
            return config.POWERUP_SCORE_COLOR
        else:
            return (255, 255, 255)
            
    def move(self):
        self.y += self.speed
        self.rect.y = self.y
        
        self.animation_angle += 0.1
        if self.animation_angle > 6.28:
            self.animation_angle = 0
            
        self.animation_scale += 0.02 * self.animation_direction
        if self.animation_scale > 1.15 or self.animation_scale < 0.85:
            self.animation_direction = -self.animation_direction
                
    def draw(self):
        center_x = self.x + self.width // 2
        center_y = self.y + self.height // 2
        radius = int(self.size // 2 * self.animation_scale)
        
        pygame.draw.circle(
            config.screen,
            self.color,
            (center_x, center_y),
            radius
        )
        
        pygame.draw.circle(
            config.screen,
            (255, 255, 255),
            (center_x, center_y),
            radius,
            2
        )
        
        self._draw_symbol(center_x, center_y, radius)
        
    def _draw_symbol(self, center_x, center_y, radius):
        symbol_color = (255, 255, 255)
        inner_radius = radius // 2
        
        if self.type == config.POWERUP_TYPE_INVINCIBLE:
            for i in range(5):
                angle = self.animation_angle + i * (6.28 / 5)
                x = center_x + int(inner_radius * 0.7 * math.cos(angle))
                y = center_y + int(inner_radius * 0.7 * math.sin(angle))
                pygame.draw.circle(config.screen, symbol_color, (x, y), 3)
                
        elif self.type == config.POWERUP_TYPE_SLOW:
            pygame.draw.rect(
                config.screen,
                symbol_color,
                (center_x - 4, center_y - 8, 8, 16),
                2
            )
            pygame.draw.circle(
                config.screen,
                symbol_color,
                (center_x, center_y - 10),
                2
            )
            
        elif self.type == config.POWERUP_TYPE_SCORE:
            pygame.draw.polygon(
                config.screen,
                symbol_color,
                [
                    (center_x, center_y - inner_radius // 2),
                    (center_x + inner_radius // 2, center_y),
                    (center_x, center_y + inner_radius // 2),
                    (center_x - inner_radius // 2, center_y)
                ],
                2
            )
                
    def is_off_screen(self):
        return self.y > config.SCREEN_HEIGHT


import math


class PowerUpManager:
    def __init__(self):
        self.powerups = []
        self.last_spawn_time = 0
        
        self.active_invincible = False
        self.invincible_end_time = 0
        
        self.active_slow = False
        self.slow_end_time = 0
        
        self.active_score_multiplier = 1
        self.score_multiplier_end_time = 0
        
        self.powerup_taken_callback = None
        
    def reset(self):
        self.powerups = []
        self.last_spawn_time = 0
        self.active_invincible = False
        self.invincible_end_time = 0
        self.active_slow = False
        self.slow_end_time = 0
        self.active_score_multiplier = 1
        self.score_multiplier_end_time = 0
        
    def spawn_powerup(self, current_time):
        if current_time - self.last_spawn_time > config.POWERUP_SPAWN_INTERVAL:
            if random.random() < 0.7:
                self.powerups.append(PowerUp())
            self.last_spawn_time = current_time
            
    def update(self, current_time):
        for powerup in self.powerups[:]:
            powerup.move()
            if powerup.is_off_screen():
                self.powerups.remove(powerup)
                
        if self.active_invincible and current_time > self.invincible_end_time:
            self.active_invincible = False
            
        if self.active_slow and current_time > self.slow_end_time:
            self.active_slow = False
            
        if self.active_score_multiplier > 1 and current_time > self.score_multiplier_end_time:
            self.active_score_multiplier = 1
            
    def draw(self):
        for powerup in self.powerups:
            powerup.draw()
            
    def check_collision(self, player_rect, current_time):
        for powerup in self.powerups[:]:
            if player_rect.colliderect(powerup.rect):
                self._activate_powerup(powerup.type, current_time)
                self.powerups.remove(powerup)
                if self.powerup_taken_callback:
                    self.powerup_taken_callback(powerup.type)
                return powerup.type
        return None
        
    def _activate_powerup(self, powerup_type, current_time):
        if powerup_type == config.POWERUP_TYPE_INVINCIBLE:
            self.active_invincible = True
            self.invincible_end_time = current_time + config.POWERUP_DURATION
            
        elif powerup_type == config.POWERUP_TYPE_SLOW:
            self.active_slow = True
            self.slow_end_time = current_time + config.POWERUP_DURATION
            
        elif powerup_type == config.POWERUP_TYPE_SCORE:
            self.active_score_multiplier = config.SCORE_MULTIPLIER
            self.score_multiplier_end_time = current_time + config.POWERUP_DURATION
            
    def is_invincible_active(self):
        return self.active_invincible
        
    def is_slow_active(self):
        return self.active_slow
        
    def get_score_multiplier(self):
        return self.active_score_multiplier
        
    def get_invincible_remaining_time(self, current_time):
        if self.active_invincible:
            remaining = max(0, self.invincible_end_time - current_time)
            return remaining / 1000.0
        return 0
        
    def get_slow_remaining_time(self, current_time):
        if self.active_slow:
            remaining = max(0, self.slow_end_time - current_time)
            return remaining / 1000.0
        return 0
        
    def get_score_multiplier_remaining_time(self, current_time):
        if self.active_score_multiplier > 1:
            remaining = max(0, self.score_multiplier_end_time - current_time)
            return remaining / 1000.0
        return 0
        
    def set_powerup_taken_callback(self, callback):
        self.powerup_taken_callback = callback
