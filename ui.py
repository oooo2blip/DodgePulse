import pygame
import config


class Button:
    def __init__(self, x, y, width, height, text, font, 
                 color=None, hover_color=None, text_color=None,
                 callback=None):
        self.rect = pygame.Rect(x, y, width, height)
        self.text = text
        self.font = font
        
        if color is None:
            color = config.UI_BUTTON_COLOR
        if hover_color is None:
            hover_color = config.UI_BUTTON_HOVER_COLOR
        if text_color is None:
            text_color = config.UI_BUTTON_TEXT_COLOR
            
        self.color = color
        self.hover_color = hover_color
        self.text_color = text_color
        self.callback = callback
        
        self.is_hovered = False
        self.enabled = True
        
    def draw(self, screen):
        if self.is_hovered and self.enabled:
            current_color = self.hover_color
        else:
            current_color = self.color
            
        if not self.enabled:
            current_color = (
                current_color[0] // 2,
                current_color[1] // 2,
                current_color[2] // 2
            )
            
        pygame.draw.rect(screen, current_color, self.rect, border_radius=8)
        pygame.draw.rect(screen, (255, 255, 255), self.rect, 2, border_radius=8)
        
        text_surface = self.font.render(self.text, True, self.text_color)
        text_rect = text_surface.get_rect()
        text_rect.center = self.rect.center
        screen.blit(text_surface, text_rect)
        
    def handle_event(self, event, mouse_pos=None):
        if not self.enabled:
            return False
            
        if mouse_pos is None:
            mouse_pos = pygame.mouse.get_pos()
            
        self.is_hovered = self.rect.collidepoint(mouse_pos)
        
        if event.type == pygame.MOUSEBUTTONDOWN and self.is_hovered:
            if self.callback:
                self.callback()
            return True
            
        return False
        
    def set_enabled(self, enabled):
        self.enabled = enabled
        
    def set_text(self, text):
        self.text = text


class Title:
    def __init__(self, text, font, color=None, y_offset=0, pulse=True):
        self.text = text
        self.font = font
        if color is None:
            color = config.UI_TITLE_COLOR
        self.color = color
        self.y_offset = y_offset
        self.pulse = pulse
        self.angle = 0
        
    def update(self):
        if self.pulse:
            self.angle += 0.05
            if self.angle > 6.28:
                self.angle = 0
                
    def draw(self, screen):
        text_surface = self.font.render(self.text, True, self.color)
        text_rect = text_surface.get_rect()
        
        y = config.SCREEN_HEIGHT // 3 + self.y_offset
        if self.pulse:
            import math
            y += int(10 * math.sin(self.angle))
            
        text_rect.centerx = config.SCREEN_WIDTH // 2
        text_rect.y = y
        
        shadow_surface = self.font.render(self.text, True, (0, 0, 0))
        shadow_rect = shadow_surface.get_rect()
        shadow_rect.centerx = text_rect.centerx + 3
        shadow_rect.y = y + 3
        screen.blit(shadow_surface, shadow_rect)
        
        screen.blit(text_surface, text_rect)


class GameStatsDisplay:
    def __init__(self, font_small, font_medium):
        self.font_small = font_small
        self.font_medium = font_medium
        
    def draw_game_hud(self, score, level, level_name, level_color,
                      invincible_active, invincible_time,
                      slow_active, slow_time,
                      score_multiplier, score_multiplier_time):
        self._draw_score(score)
        self._draw_level(level, level_name, level_color)
        
        powerup_y = 80
        if invincible_active:
            self._draw_powerup_status("无敌", int(invincible_time), 
                                       config.POWERUP_INVINCIBLE_COLOR, powerup_y)
            powerup_y += 35
            
        if slow_active:
            self._draw_powerup_status("减速", int(slow_time),
                                       config.POWERUP_SLOW_COLOR, powerup_y)
            powerup_y += 35
            
        if score_multiplier > 1:
            self._draw_powerup_status(f"双倍得分", int(score_multiplier_time),
                                       config.POWERUP_SCORE_COLOR, powerup_y)
            
    def _draw_score(self, score):
        text = f"分数: {score}"
        text_surface = self.font_medium.render(text, True, config.TEXT_COLOR)
        config.screen.blit(text_surface, (20, 15))
        
    def _draw_level(self, level, level_name, level_color):
        text = f"关卡 {level}: {level_name}"
        text_surface = self.font_small.render(text, True, level_color)
        
        text_rect = text_surface.get_rect()
        text_rect.topright = (config.SCREEN_WIDTH - 20, 15)
        config.screen.blit(text_surface, text_rect)
        
    def _draw_powerup_status(self, name, remaining_seconds, color, y):
        text = f"{name}: {remaining_seconds}s"
        text_surface = self.font_small.render(text, True, color)
        config.screen.blit(text_surface, (20, y))


class PowerUpNotification:
    def __init__(self, font):
        self.font = font
        self.notifications = []
        
    def add_notification(self, powerup_type):
        if powerup_type == config.POWERUP_TYPE_INVINCIBLE:
            text = "获得无敌!"
            color = config.POWERUP_INVINCIBLE_COLOR
        elif powerup_type == config.POWERUP_TYPE_SLOW:
            text = "敌人减速!"
            color = config.POWERUP_SLOW_COLOR
        elif powerup_type == config.POWERUP_TYPE_SCORE:
            text = "双倍得分!"
            color = config.POWERUP_SCORE_COLOR
        else:
            text = "获得道具!"
            color = (255, 255, 255)
            
        self.notifications.append({
            "text": text,
            "color": color,
            "frames": 0,
            "max_frames": 120
        })
        
    def update(self):
        for notification in self.notifications[:]:
            notification["frames"] += 1
            if notification["frames"] >= notification["max_frames"]:
                self.notifications.remove(notification)
                
    def draw(self):
        for i, notification in enumerate(self.notifications):
            progress = notification["frames"] / notification["max_frames"]
            
            if progress < 0.1:
                alpha = int(255 * (progress / 0.1))
            elif progress > 0.8:
                alpha = int(255 * ((1 - progress) / 0.2))
            else:
                alpha = 255
                
            text_surface = self.font.render(notification["text"], True, notification["color"])
            text_surface.set_alpha(max(0, alpha))
            
            text_rect = text_surface.get_rect()
            text_rect.centerx = config.SCREEN_WIDTH // 2
            text_rect.y = 100 + i * 40
            
            config.screen.blit(text_surface, text_rect)


class PauseOverlay:
    def __init__(self, font_large, font_medium):
        self.font_large = font_large
        self.font_medium = font_medium
        
    def draw(self):
        overlay = pygame.Surface((config.SCREEN_WIDTH, config.SCREEN_HEIGHT))
        overlay.set_alpha(128)
        overlay.fill((0, 0, 0))
        config.screen.blit(overlay, (0, 0))
        
        text_surface = self.font_large.render("游戏暂停", True, config.TEXT_COLOR)
        text_rect = text_surface.get_rect()
        text_rect.center = (config.SCREEN_WIDTH // 2, config.SCREEN_HEIGHT // 2 - 30)
        config.screen.blit(text_surface, text_rect)
        
        hint_surface = self.font_medium.render("按 ESC 继续游戏", True, (200, 200, 200))
        hint_rect = hint_surface.get_rect()
        hint_rect.center = (config.SCREEN_WIDTH // 2, config.SCREEN_HEIGHT // 2 + 30)
        config.screen.blit(hint_surface, hint_rect)
