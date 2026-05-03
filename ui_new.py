import pygame
import config
from typing import List, Dict, Optional


def get_chinese_font(size):
    font_names = ["microsoftyahei", "simhei", "simsun", "msyh", "meiryo", "msgothic"]
    for name in font_names:
        try:
            font = pygame.font.SysFont(name, size)
            test = font.render("测试", True, (255, 255, 255))
            return font
        except:
            continue
    return pygame.font.Font(None, size)


class AugmentOptionCard:
    def __init__(self, augment: Dict, index: int, x: int, y: int, width: int, height: int):
        self.augment = augment
        self.index = index
        self.rect = pygame.Rect(x, y, width, height)
        self.is_hovered = False
        self.selected = False
        
        self.font_large = get_chinese_font(28)
        self.font_medium = get_chinese_font(20)
        self.font_small = get_chinese_font(16)
        
        category_colors = {
            "offense": (255, 100, 100),
            "defense": (100, 100, 255),
            "movement": (100, 255, 100),
            "utility": (255, 215, 0)
        }
        self.category_color = category_colors.get(augment.get("category", "utility"), (200, 200, 200))
        
        tier_colors = {1: (192, 192, 192), 2: (100, 149, 237), 3: (255, 215, 0)}
        self.tier_color = tier_colors.get(augment.get("tier", 1), (255, 255, 255))
        
        tier_names = {1: "普通", 2: "稀有", 3: "史诗"}
        self.tier_name = tier_names.get(augment.get("tier", 1), "普通")
    
    def update(self, mouse_pos: tuple):
        self.is_hovered = self.rect.collidepoint(mouse_pos)
    
    def draw(self, screen):
        if self.is_hovered:
            bg_color = (60, 60, 80)
            border_color = (255, 255, 255)
        else:
            bg_color = (40, 40, 60)
            border_color = self.tier_color
        
        pygame.draw.rect(screen, bg_color, self.rect, border_radius=10)
        pygame.draw.rect(screen, border_color, self.rect, 3, border_radius=10)
        
        tier_text = f"{self.tier_name} ({self.index + 1})"
        tier_surface = self.font_small.render(tier_text, True, self.tier_color)
        tier_rect = tier_surface.get_rect()
        tier_rect.centerx = self.rect.centerx
        tier_rect.top = self.rect.top + 10
        screen.blit(tier_surface, tier_rect)
        
        category_rect = pygame.Rect(self.rect.centerx - 30, self.rect.top + 35, 60, 4)
        pygame.draw.rect(screen, self.category_color, category_rect, border_radius=2)
        
        name_surface = self.font_large.render(self.augment.get("name", "未知"), True, (255, 255, 255))
        name_rect = name_surface.get_rect()
        name_rect.centerx = self.rect.centerx
        name_rect.top = self.rect.top + 50
        screen.blit(name_surface, name_rect)
        
        desc = self.augment.get("description", "")
        words = desc.split()
        lines = []
        current_line = ""
        for word in words:
            test_line = current_line + (" " if current_line else "") + word
            test_surface = self.font_medium.render(test_line, True, (255, 255, 255))
            if test_surface.get_width() > self.rect.width - 30:
                if current_line:
                    lines.append(current_line)
                current_line = word
            else:
                current_line = test_line
        if current_line:
            lines.append(current_line)
        
        for i, line in enumerate(lines):
            desc_surface = self.font_medium.render(line, True, (180, 180, 180))
            desc_rect = desc_surface.get_rect()
            desc_rect.centerx = self.rect.centerx
            desc_rect.top = self.rect.top + 90 + i * 25
            screen.blit(desc_surface, desc_rect)
        
        key_hint = f"按 {self.index + 1} 选择"
        hint_surface = self.font_small.render(key_hint, True, (100, 100, 100))
        hint_rect = hint_surface.get_rect()
        hint_rect.centerx = self.rect.centerx
        hint_rect.bottom = self.rect.bottom - 15
        screen.blit(hint_surface, hint_rect)


class AugmentSelectionUI:
    def __init__(self):
        self.font_large = get_chinese_font(48)
        self.font_medium = get_chinese_font(32)
        self.font_small = get_chinese_font(24)
        
        self.options: List[AugmentOptionCard] = []
        self.active = False
        self.selected_index: Optional[int] = None
    
    def show_options(self, augments: List[Dict]):
        self.options = []
        self.active = True
        self.selected_index = None
        
        card_width = 220
        card_height = 200
        spacing = 30
        
        total_width = len(augments) * card_width + (len(augments) - 1) * spacing
        start_x = (config.SCREEN_WIDTH - total_width) // 2
        start_y = config.SCREEN_HEIGHT // 2 - card_height // 2 + 50
        
        for i, augment in enumerate(augments):
            x = start_x + i * (card_width + spacing)
            card = AugmentOptionCard(augment, i, x, start_y, card_width, card_height)
            self.options.append(card)
    
    def hide(self):
        self.active = False
        self.options = []
    
    def update(self, mouse_pos: tuple):
        for card in self.options:
            card.update(mouse_pos)
    
    def handle_click(self, mouse_pos: tuple) -> Optional[int]:
        for i, card in enumerate(self.options):
            if card.rect.collidepoint(mouse_pos):
                self.selected_index = i
                return i
        return None
    
    def handle_key(self, key: int) -> Optional[int]:
        if pygame.K_1 <= key <= pygame.K_3:
            index = key - pygame.K_1
            if 0 <= index < len(self.options):
                self.selected_index = index
                return index
        return None
    
    def draw(self, screen):
        if not self.active:
            return
        
        overlay = pygame.Surface((config.SCREEN_WIDTH, config.SCREEN_HEIGHT))
        overlay.set_alpha(200)
        overlay.fill((0, 0, 0))
        screen.blit(overlay, (0, 0))
        
        title_surface = self.font_large.render("选择强化", True, (255, 215, 0))
        title_rect = title_surface.get_rect()
        title_rect.centerx = config.SCREEN_WIDTH // 2
        title_rect.top = 80
        screen.blit(title_surface, title_rect)
        
        subtitle_surface = self.font_small.render("选择一项强化来增强你的能力", True, (180, 180, 180))
        subtitle_rect = subtitle_surface.get_rect()
        subtitle_rect.centerx = config.SCREEN_WIDTH // 2
        subtitle_rect.top = 150
        screen.blit(subtitle_surface, subtitle_rect)
        
        for card in self.options:
            card.draw(screen)


class BuildDisplayUI:
    def __init__(self):
        self.font_large = get_chinese_font(48)
        self.font_medium = get_chinese_font(28)
        self.font_small = get_chinese_font(20)
        self.font_tiny = get_chinese_font(16)
        
        self.augments: List[Dict] = []
        self.score = 0
        self.level = 1
    
    def set_build_data(self, augments: List[Dict], score: int, level: int):
        self.augments = augments
        self.score = score
        self.level = level
    
    def draw(self, screen, y_offset: int = 0):
        if not self.augments:
            return
        
        title_surface = self.font_medium.render("本局 Build 组合", True, (255, 215, 0))
        title_rect = title_surface.get_rect()
        title_rect.centerx = config.SCREEN_WIDTH // 2
        title_rect.top = config.SCREEN_HEIGHT * 0.42 + y_offset
        screen.blit(title_surface, title_rect)
        
        category_colors = {
            "offense": (255, 100, 100),
            "defense": (100, 100, 255),
            "movement": (100, 255, 100),
            "utility": (255, 215, 0)
        }
        
        tier_colors = {1: (192, 192, 192), 2: (100, 149, 237), 3: (255, 215, 0)}
        
        items_per_row = 4
        item_width = 140
        item_height = 80
        spacing = 15
        
        total_items = len(self.augments)
        num_rows = (total_items + items_per_row - 1) // items_per_row
        
        total_width = min(items_per_row, total_items) * item_width + (min(items_per_row, total_items) - 1) * spacing
        start_x = (config.SCREEN_WIDTH - total_width) // 2
        start_y = title_rect.bottom + 20
        
        for row in range(num_rows):
            row_items = self.augments[row * items_per_row:(row + 1) * items_per_row]
            row_width = len(row_items) * item_width + (len(row_items) - 1) * spacing
            row_start_x = (config.SCREEN_WIDTH - row_width) // 2
            
            for col, augment in enumerate(row_items):
                x = row_start_x + col * (item_width + spacing)
                y = start_y + row * (item_height + spacing)
                
                rect = pygame.Rect(x, y, item_width, item_height)
                
                category = augment.get("category", "utility")
                tier = augment.get("tier", 1)
                bg_color = category_colors.get(category, (100, 100, 100))
                border_color = tier_colors.get(tier, (255, 255, 255))
                
                bg_surface = pygame.Surface((item_width, item_height))
                bg_surface.set_alpha(100)
                bg_surface.fill(bg_color)
                screen.blit(bg_surface, (x, y))
                
                pygame.draw.rect(screen, border_color, rect, 2, border_radius=5)
                
                name = augment.get("name", "未知")
                name_words = name.split()
                if len(name_words) > 2:
                    name = " ".join(name_words[:2]) + "..."
                
                name_surface = self.font_tiny.render(name, True, (255, 255, 255))
                name_rect = name_surface.get_rect()
                name_rect.centerx = rect.centerx
                name_rect.top = rect.top + 10
                screen.blit(name_surface, name_rect)
                
                tier_names = {1: "普通", 2: "稀有", 3: "史诗"}
                tier_text = tier_names.get(tier, "普通")
                tier_surface = self.font_tiny.render(tier_text, True, border_color)
                tier_rect = tier_surface.get_rect()
                tier_rect.centerx = rect.centerx
                tier_rect.top = rect.top + 35
                screen.blit(tier_surface, tier_rect)
        
        count_text = f"共 {len(self.augments)} 项强化"
        count_surface = self.font_small.render(count_text, True, (180, 180, 180))
        count_rect = count_surface.get_rect()
        count_rect.centerx = config.SCREEN_WIDTH // 2
        count_rect.top = start_y + num_rows * (item_height + spacing) + 10
        screen.blit(count_surface, count_rect)


class SkillCooldownDisplay:
    def __init__(self):
        self.font = get_chinese_font(14)
        self.dash_cooldown = 0.0
        self.dash_max_cooldown = 3000.0
        self.dash_active = False
        
        self.shield_cooldown = 0.0
        self.shield_max_cooldown = 8000.0
        self.shield_active = False
    
    def update_skills(self, skills: Dict):
        dash = skills.get("dash", {})
        self.dash_cooldown = dash.get("current_cooldown", 0.0)
        self.dash_max_cooldown = dash.get("cooldown", 3000.0)
        self.dash_active = dash.get("active", False)
        
        shield = skills.get("shield", {})
        self.shield_cooldown = shield.get("current_cooldown", 0.0)
        self.shield_max_cooldown = shield.get("cooldown", 8000.0)
        self.shield_active = shield.get("active", False)
    
    def draw(self, screen):
        bar_width = 120
        bar_height = 12
        x = config.SCREEN_WIDTH - bar_width - 20
        y = config.SCREEN_HEIGHT - bar_height * 2 - 30
        
        self._draw_skill_bar(screen, x, y, bar_width, bar_height,
                              "冲刺 [空格]", self.dash_cooldown, self.dash_max_cooldown,
                              self.dash_active, (0, 200, 255))
        
        y += bar_height + 10
        self._draw_skill_bar(screen, x, y, bar_width, bar_height,
                              "护盾 [Shift]", self.shield_cooldown, self.shield_max_cooldown,
                              self.shield_active, (255, 200, 0))
    
    def _draw_skill_bar(self, screen, x, y, width, height, name, 
                        current_cooldown, max_cooldown, is_active, color):
        bg_rect = pygame.Rect(x, y, width, height)
        pygame.draw.rect(screen, (40, 40, 40), bg_rect, border_radius=3)
        
        if is_active:
            fill_rect = pygame.Rect(x, y, width, height)
            pygame.draw.rect(screen, color, fill_rect, border_radius=3)
            alpha_surface = pygame.Surface((width, height))
            alpha_surface.set_alpha(100)
            alpha_surface.fill(color)
            screen.blit(alpha_surface, (x, y))
        elif current_cooldown > 0:
            progress = 1 - (current_cooldown / max_cooldown)
            fill_width = int(width * progress)
            fill_rect = pygame.Rect(x, y, fill_width, height)
            pygame.draw.rect(screen, (80, 80, 80), fill_rect, border_radius=3)
        else:
            fill_rect = pygame.Rect(x, y, width, height)
            pygame.draw.rect(screen, color, fill_rect, border_radius=3)
        
        pygame.draw.rect(screen, (100, 100, 100), bg_rect, 1, border_radius=3)
        
        text = name
        if current_cooldown > 0 and not is_active:
            text = f"{name} ({current_cooldown/1000:.1f}s)"
        elif is_active:
            text = f"{name} [激活中]"
        
        text_surface = self.font.render(text, True, (200, 200, 200))
        text_rect = text_surface.get_rect()
        text_rect.x = x - 5
        text_rect.centery = y + height // 2
        screen.blit(text_surface, text_rect)


class HUDDisplay:
    def __init__(self):
        self.font_large = get_chinese_font(36)
        self.font_medium = get_chinese_font(28)
        self.font_small = get_chinese_font(20)
        
        self.score = 0
        self.level = 1
        self.level_name = "入门"
        self.level_color = (100, 200, 100)
        
        self.active_powerups: List[Dict] = []
    
    def update(self, score: int, level: int, level_name: str, level_color: tuple):
        self.score = score
        self.level = level
        self.level_name = level_name
        self.level_color = level_color
    
    def add_powerup(self, powerup_type: str, remaining: float):
        for p in self.active_powerups:
            if p["type"] == powerup_type:
                p["remaining"] = remaining
                return
        self.active_powerups.append({"type": powerup_type, "remaining": remaining})
    
    def remove_powerup(self, powerup_type: str):
        self.active_powerups = [p for p in self.active_powerups if p["type"] != powerup_type]
    
    def draw(self, screen):
        score_text = f"分数: {self.score}"
        score_surface = self.font_medium.render(score_text, True, config.TEXT_COLOR)
        screen.blit(score_surface, (20, 15))
        
        level_text = f"关卡 {self.level}: {self.level_name}"
        level_surface = self.font_small.render(level_text, True, self.level_color)
        level_rect = level_surface.get_rect()
        level_rect.topright = (config.SCREEN_WIDTH - 20, 15)
        screen.blit(level_surface, level_rect)
        
        powerup_y = 70
        powerup_colors = {
            "invincible": config.POWERUP_INVINCIBLE_COLOR,
            "slow": config.POWERUP_SLOW_COLOR,
            "score": config.POWERUP_SCORE_COLOR,
            "magnet": (138, 43, 226)
        }
        powerup_names = {
            "invincible": "无敌",
            "slow": "减速",
            "score": "双倍得分",
            "magnet": "磁铁"
        }
        
        for powerup in self.active_powerups[:]:
            powerup["remaining"] -= 16
            if powerup["remaining"] <= 0:
                self.remove_powerup(powerup["type"])
                continue
            
            color = powerup_colors.get(powerup["type"], (255, 255, 255))
            name = powerup_names.get(powerup["type"], "道具")
            remaining_sec = int(powerup["remaining"] / 1000)
            
            text = f"{name}: {remaining_sec}s"
            text_surface = self.font_small.render(text, True, color)
            screen.blit(text_surface, (20, powerup_y))
            powerup_y += 30
