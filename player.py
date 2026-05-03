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
        self.invincible = False
        self.animation_scale = 1.0
        self.animation_direction = 1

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

    def set_invincible(self, invincible):
        self.invincible = invincible

    def draw(self):
        draw_color = config.PLAYER_INVINCIBLE_COLOR if self.invincible else self.color
        
        self.animation_scale += 0.01 * self.animation_direction
        if self.animation_scale > 1.05 or self.animation_scale < 0.95:
            self.animation_direction = -self.animation_direction
            
        scaled_width = int(self.width * self.animation_scale)
        scaled_height = int(self.height * self.animation_scale)
        offset_x = (self.width - scaled_width) // 2
        offset_y = (self.height - scaled_height) // 2
        
        scaled_rect = pygame.Rect(
            self.x + offset_x,
            self.y + offset_y,
            scaled_width,
            scaled_height
        )
        
        pygame.draw.rect(config.screen, draw_color, scaled_rect)
        
        inner_color = (0, 200, 0) if not self.invincible else (215, 180, 0)
        pygame.draw.rect(config.screen, inner_color, scaled_rect.inflate(-4, -4))
        
        if self.invincible:
            pygame.draw.rect(
                config.screen,
                (255, 255, 255),
                scaled_rect,
                3
            )
