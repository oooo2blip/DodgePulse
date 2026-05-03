import pygame
import config
import math


class BlinkAnimation:
    def __init__(self, speed=None):
        if speed is None:
            speed = config.ANIMATION_BLINK_SPEED
        self.speed = speed
        self.frame = 0
        self.visible = True
        
    def update(self):
        self.frame += 1
        if self.frame >= self.speed:
            self.frame = 0
            self.visible = not self.visible
        return self.visible
        
    def reset(self):
        self.frame = 0
        self.visible = True
        
    def is_visible(self):
        return self.visible


class ScaleAnimation:
    def __init__(self, start_scale=1.0, target_scale=1.2, speed=None):
        if speed is None:
            speed = config.ANIMATION_SCALE_SPEED
        self.start_scale = start_scale
        self.target_scale = target_scale
        self.speed = speed
        self.current_scale = start_scale
        self.direction = 1
        
    def update(self):
        if self.direction == 1:
            self.current_scale += self.speed
            if self.current_scale >= self.target_scale:
                self.current_scale = self.target_scale
                self.direction = -1
        else:
            self.current_scale -= self.speed
            if self.current_scale <= self.start_scale:
                self.current_scale = self.start_scale
                self.direction = 1
        return self.current_scale
        
    def get_scale(self):
        return self.current_scale
        
    def reset(self):
        self.current_scale = self.start_scale
        self.direction = 1


class PulseAnimation:
    def __init__(self, min_scale=0.95, max_scale=1.05, speed=None):
        if speed is None:
            speed = config.ANIMATION_PULSE_SPEED
        self.min_scale = min_scale
        self.max_scale = max_scale
        self.speed = speed
        self.angle = 0
        
    def update(self):
        self.angle += self.speed
        if self.angle > 6.28318:
            self.angle = 0
        return self.get_scale()
        
    def get_scale(self):
        mid = (self.max_scale + self.min_scale) / 2
        amplitude = (self.max_scale - self.min_scale) / 2
        return mid + amplitude * math.sin(self.angle)
        
    def reset(self):
        self.angle = 0


class ScrollBackground:
    def __init__(self, speed=None, num_stars=50):
        if speed is None:
            speed = config.BG_SCROLL_SPEED
        self.speed = speed
        self.num_stars = num_stars
        self.stars = []
        self._init_stars()
        
    def _init_stars(self):
        import random
        self.stars = []
        for _ in range(self.num_stars):
            star = {
                "x": random.randint(0, config.SCREEN_WIDTH),
                "y": random.randint(0, config.SCREEN_HEIGHT),
                "size": random.randint(1, 3),
                "speed": random.uniform(0.5, 2.0) * self.speed,
                "color": (
                    random.randint(100, 255),
                    random.randint(100, 255),
                    random.randint(200, 255)
                )
            }
            self.stars.append(star)
            
    def update(self):
        for star in self.stars:
            star["y"] += star["speed"]
            if star["y"] > config.SCREEN_HEIGHT:
                import random
                star["y"] = -star["size"]
                star["x"] = random.randint(0, config.SCREEN_WIDTH)
                
    def draw(self, base_color=None):
        if base_color is None:
            base_color = config.BG_COLOR
            
        config.screen.fill(base_color)
        
        for star in self.stars:
            pygame.draw.circle(
                config.screen,
                star["color"],
                (int(star["x"]), int(star["y"])),
                star["size"]
            )


class GradientBackground:
    def __init__(self, speed=None):
        if speed is None:
            speed = config.BG_GRADIENT_SPEED
        self.speed = speed
        self.angle = 0
        self.base_color = config.BG_COLOR
        
    def update(self):
        self.angle += self.speed
        if self.angle > 6.28318:
            self.angle = 0
            
    def get_gradient_color(self):
        r = int(self.base_color[0] + 20 * math.sin(self.angle))
        g = int(self.base_color[1] + 30 * math.sin(self.angle + 2.094))
        b = int(self.base_color[2] + 40 * math.sin(self.angle + 4.188))
        
        r = max(0, min(255, r))
        g = max(0, min(255, g))
        b = max(0, min(255, b))
        
        return (r, g, b)
        
    def draw(self):
        color = self.get_gradient_color()
        config.screen.fill(color)


class LevelUpAnimation:
    def __init__(self, duration_frames=90):
        self.duration_frames = duration_frames
        self.current_frame = 0
        self.is_active = False
        self.level_text = ""
        self.alpha = 0
        
    def start(self, level_number, level_name):
        self.is_active = True
        self.current_frame = 0
        self.level_text = f"关卡 {level_number}: {level_name}"
        self.alpha = 0
        
    def update(self):
        if not self.is_active:
            return False
            
        self.current_frame += 1
        
        fade_in_duration = self.duration_frames // 3
        static_duration = self.duration_frames // 3
        fade_out_duration = self.duration_frames - fade_in_duration - static_duration
        
        if self.current_frame <= fade_in_duration:
            self.alpha = int(255 * (self.current_frame / fade_in_duration))
        elif self.current_frame <= fade_in_duration + static_duration:
            self.alpha = 255
        elif self.current_frame <= self.duration_frames:
            progress = (self.current_frame - fade_in_duration - static_duration) / fade_out_duration
            self.alpha = int(255 * (1 - progress))
        else:
            self.is_active = False
            self.alpha = 0
            return False
            
        return self.is_active
        
    def draw(self, font):
        if not self.is_active or self.alpha <= 0:
            return
            
        text_surface = font.render(self.level_text, True, config.UI_HIGHLIGHT_COLOR)
        text_surface.set_alpha(self.alpha)
        
        scale = 1.0
        fade_in_duration = self.duration_frames // 3
        if self.current_frame <= fade_in_duration:
            scale = 0.8 + 0.4 * (self.current_frame / fade_in_duration)
            
        center_x = config.SCREEN_WIDTH // 2
        center_y = config.SCREEN_HEIGHT // 2 - 50
        
        scaled_width = int(text_surface.get_width() * scale)
        scaled_height = int(text_surface.get_height() * scale)
        
        if scale != 1.0:
            scaled_surface = pygame.transform.scale(text_surface, (scaled_width, scaled_height))
            text_rect = scaled_surface.get_rect()
            text_rect.center = (center_x, center_y)
            config.screen.blit(scaled_surface, text_rect)
        else:
            text_rect = text_surface.get_rect()
            text_rect.center = (center_x, center_y)
            config.screen.blit(text_surface, text_rect)
