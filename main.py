import pygame
import sys
import config
from player import Player
from enemy import EnemyManager
from level import LevelManager
from powerup import PowerUpManager
from data_manager import DataManager
from animation import ScrollBackground, GradientBackground, BlinkAnimation, LevelUpAnimation
from ui import Title, GameStatsDisplay, PowerUpNotification, PauseOverlay, Button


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


class Game:
    def __init__(self):
        self.player = Player()
        self.enemy_manager = EnemyManager()
        self.level_manager = LevelManager()
        self.powerup_manager = PowerUpManager()
        self.data_manager = DataManager()
        
        self.game_state = config.GAME_STATE_START
        self.score = 0
        self.start_time = 0
        self.elapsed_time = 0
        
        self.font_large = get_chinese_font(74)
        self.font_medium = get_chinese_font(48)
        self.font_small = get_chinese_font(36)
        self.font_tiny = get_chinese_font(24)
        
        self.scroll_bg = ScrollBackground()
        self.gradient_bg = GradientBackground()
        self.blink_animation = BlinkAnimation()
        self.level_up_animation = LevelUpAnimation()
        
        self.title_screen_title = Title("DODGE PULSE", self.font_large, config.UI_TITLE_COLOR, -20)
        self.title_screen_subtitle = Title("躲避脉冲", self.font_medium, config.TEXT_COLOR, 40, pulse=False)
        
        self.stats_display = GameStatsDisplay(self.font_small, self.font_medium)
        self.powerup_notification = PowerUpNotification(self.font_small)
        self.pause_overlay = PauseOverlay(self.font_large, self.font_medium)
        
        self.buttons = self._create_buttons()
        
        self.level_manager.set_level_up_callback(self._on_level_up)
        self.powerup_manager.set_powerup_taken_callback(self._on_powerup_taken)
        
    def _create_buttons(self):
        buttons = {}
        
        btn_width = 200
        btn_height = 50
        center_x = config.SCREEN_WIDTH // 2 - btn_width // 2
        
        buttons["start"] = Button(
            center_x, int(config.SCREEN_HEIGHT * 0.82),
            btn_width, btn_height,
            "开始游戏", self.font_small,
            callback=self._start_game
        )
        
        buttons["restart"] = Button(
            center_x, int(config.SCREEN_HEIGHT * 0.78),
            btn_width, btn_height,
            "重新开始", self.font_small,
            callback=self._reset_and_start
        )
        
        buttons["quit"] = Button(
            center_x, int(config.SCREEN_HEIGHT * 0.88),
            btn_width, btn_height,
            "退出游戏", self.font_small,
            callback=self._quit_game
        )
        
        return buttons
        
    def _start_game(self):
        self.game_state = config.GAME_STATE_RUNNING
        self.start_time = pygame.time.get_ticks()
        self.reset_game()
        
    def _reset_and_start(self):
        self.reset_game()
        self.game_state = config.GAME_STATE_RUNNING
        self.start_time = pygame.time.get_ticks()
        
    def _quit_game(self):
        pygame.quit()
        sys.exit()
        
    def _on_level_up(self, level):
        level_data = self.level_manager.get_current_level_data()
        self.level_up_animation.start(level, level_data.get("name", ""))
        
    def _on_powerup_taken(self, powerup_type):
        self.powerup_notification.add_notification(powerup_type)
        
    def reset_game(self):
        self.player = Player()
        self.enemy_manager = EnemyManager()
        self.enemy_manager.set_level_manager(self.level_manager)
        self.level_manager.reset()
        self.powerup_manager.reset()
        self.score = 0
        self.elapsed_time = 0
        self.powerup_notification = PowerUpNotification(self.font_small)
        self.level_up_animation = LevelUpAnimation()
        self.level_manager.set_level_up_callback(self._on_level_up)
        
    def draw_text(self, text, font, color, x, y, center=True):
        text_surface = font.render(text, True, color)
        text_rect = text_surface.get_rect()
        if center:
            text_rect.center = (x, y)
        else:
            text_rect.topleft = (x, y)
        config.screen.blit(text_surface, text_rect)
        
    def draw_start_screen(self):
        self.scroll_bg.update()
        self.scroll_bg.draw()
        self.gradient_bg.update()
        
        self.draw_text("DODGE PULSE", self.font_large, config.UI_TITLE_COLOR,
                      config.SCREEN_WIDTH // 2, int(config.SCREEN_HEIGHT * 0.15))
        self.draw_text("躲避脉冲", self.font_medium, config.TEXT_COLOR,
                      config.SCREEN_WIDTH // 2, int(config.SCREEN_HEIGHT * 0.25))
        
        stats = self.data_manager.get_stats_dict()
        if stats["high_score"] > 0:
            high_score_text = f"最高分: {stats['high_score']}"
            self.draw_text(high_score_text, self.font_small, config.UI_HIGHLIGHT_COLOR,
                          config.SCREEN_WIDTH // 2, int(config.SCREEN_HEIGHT * 0.38))
            if stats["total_games"] > 0:
                self.draw_text(f"总游戏次数: {stats['total_games']}", self.font_tiny, 
                              (180, 180, 180),
                              config.SCREEN_WIDTH // 2, int(config.SCREEN_HEIGHT * 0.44))
        
        self.draw_text("操作说明", self.font_medium, config.TEXT_COLOR,
                      config.SCREEN_WIDTH // 2, int(config.SCREEN_HEIGHT * 0.52))
        
        self.draw_text("方向键 或 WASD: 移动", self.font_tiny, (200, 200, 200),
                      config.SCREEN_WIDTH // 2, int(config.SCREEN_HEIGHT * 0.58))
        self.draw_text("ESC: 暂停游戏", self.font_tiny, (200, 200, 200),
                      config.SCREEN_WIDTH // 2, int(config.SCREEN_HEIGHT * 0.62))
        
        self.draw_text("收集金色=无敌 | 蓝色=减速 | 粉色=双倍得分", self.font_tiny, 
                      (150, 150, 150),
                      config.SCREEN_WIDTH // 2, int(config.SCREEN_HEIGHT * 0.70))
        
        if self.blink_animation.update():
            self.draw_text("准备开始...", self.font_small, (0, 255, 0),
                          config.SCREEN_WIDTH // 2, int(config.SCREEN_HEIGHT * 0.77))
                          
        mouse_pos = pygame.mouse.get_pos()
        self.buttons["start"].is_hovered = self.buttons["start"].rect.collidepoint(mouse_pos)
        self.buttons["start"].draw(config.screen)
        
        pygame.display.flip()
        
    def draw_running_screen(self, current_time):
        self.scroll_bg.update()
        level_color = self.level_manager.get_level_color()
        
        bg_color = (
            config.BG_COLOR[0] + (level_color[0] - config.BG_COLOR[0]) // 4,
            config.BG_COLOR[1] + (level_color[1] - config.BG_COLOR[1]) // 4,
            config.BG_COLOR[2] + (level_color[2] - config.BG_COLOR[2]) // 4
        )
        self.scroll_bg.draw(base_color=bg_color)
        
        if self.powerup_manager.is_invincible_active():
            remaining = self.powerup_manager.get_invincible_remaining_time(current_time)
            if self.blink_animation.update() or remaining > 1:
                self.player.set_invincible(True)
            else:
                self.player.set_invincible(False)
        else:
            self.player.set_invincible(False)
            
        if self.powerup_manager.is_slow_active():
            self.enemy_manager.set_slow_multiplier(0.5)
        else:
            self.enemy_manager.set_slow_multiplier(1.0)
            
        self.player.draw()
        self.enemy_manager.draw()
        self.powerup_manager.draw()
        
        invincible_time = self.powerup_manager.get_invincible_remaining_time(current_time)
        slow_time = self.powerup_manager.get_slow_remaining_time(current_time)
        score_multi_time = self.powerup_manager.get_score_multiplier_remaining_time(current_time)
        
        self.stats_display.draw_game_hud(
            self.score,
            self.level_manager.current_level,
            self.level_manager.get_level_name(),
            level_color,
            self.powerup_manager.is_invincible_active(),
            invincible_time,
            self.powerup_manager.is_slow_active(),
            slow_time,
            self.powerup_manager.get_score_multiplier(),
            score_multi_time
        )
        
        self.powerup_notification.update()
        self.powerup_notification.draw()
        
        if self.level_up_animation.update():
            self.level_up_animation.draw(self.font_medium)
            
        pygame.display.flip()
        
    def draw_pause_screen(self):
        self.pause_overlay.draw()
        pygame.display.flip()
        
    def draw_game_over_screen(self):
        self.scroll_bg.draw()
        
        self.draw_text("游戏结束", self.font_large, (255, 0, 0),
                      config.SCREEN_WIDTH // 2, int(config.SCREEN_HEIGHT * 0.15))
                      
        is_new_record = self.score >= self.data_manager.get_high_score() and self.score > 0
        score_color = (255, 215, 0) if is_new_record else (255, 255, 0)
        
        if is_new_record:
            self.draw_text("🎉 新纪录! 🎉", self.font_medium, (255, 215, 0),
                          config.SCREEN_WIDTH // 2, int(config.SCREEN_HEIGHT * 0.28))
        
        self.draw_text(f"最终得分", self.font_small, (200, 200, 200),
                      config.SCREEN_WIDTH // 2, int(config.SCREEN_HEIGHT * 0.38))
        self.draw_text(f"{self.score}", self.font_large, score_color,
                      config.SCREEN_WIDTH // 2, int(config.SCREEN_HEIGHT * 0.46))
        
        stats = self.data_manager.get_stats_dict()
        
        self.draw_text("━━━━━━━━━━", self.font_medium, (100, 100, 100),
                      config.SCREEN_WIDTH // 2, int(config.SCREEN_HEIGHT * 0.55))
        
        self.draw_text(f"历史最高分", self.font_tiny, (180, 180, 180),
                      config.SCREEN_WIDTH // 4, int(config.SCREEN_HEIGHT * 0.62))
        self.draw_text(f"{stats['high_score']}", self.font_medium, config.UI_HIGHLIGHT_COLOR,
                      config.SCREEN_WIDTH // 4, int(config.SCREEN_HEIGHT * 0.68))
        
        self.draw_text(f"到达关卡", self.font_tiny, (180, 180, 180),
                      config.SCREEN_WIDTH * 3 // 4, int(config.SCREEN_HEIGHT * 0.62))
        self.draw_text(f"{self.level_manager.current_level}", self.font_medium, 
                      self.level_manager.get_level_color(),
                      config.SCREEN_WIDTH * 3 // 4, int(config.SCREEN_HEIGHT * 0.68))
        
        if self.blink_animation.update():
            self.draw_text("选择下方选项继续", self.font_small, (0, 255, 0),
                          config.SCREEN_WIDTH // 2, int(config.SCREEN_HEIGHT * 0.73))
                          
        mouse_pos = pygame.mouse.get_pos()
        self.buttons["restart"].is_hovered = self.buttons["restart"].rect.collidepoint(mouse_pos)
        self.buttons["quit"].is_hovered = self.buttons["quit"].rect.collidepoint(mouse_pos)
        
        self.buttons["restart"].draw(config.screen)
        self.buttons["quit"].draw(config.screen)
        
        pygame.display.flip()
        
    def handle_events(self, running, current_time):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
                
            if event.type == pygame.MOUSEBUTTONDOWN:
                mouse_pos = pygame.mouse.get_pos()
                
                if self.game_state == config.GAME_STATE_START:
                    if self.buttons["start"].handle_event(event, mouse_pos):
                        pass
                        
                elif self.game_state == config.GAME_STATE_GAME_OVER:
                    if self.buttons["restart"].handle_event(event, mouse_pos):
                        pass
                    if self.buttons["quit"].handle_event(event, mouse_pos):
                        pass
                        
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    if self.game_state == config.GAME_STATE_RUNNING:
                        self.game_state = config.GAME_STATE_PAUSE
                    elif self.game_state == config.GAME_STATE_PAUSE:
                        self.game_state = config.GAME_STATE_RUNNING
                        
                if event.key == pygame.K_SPACE:
                    if self.game_state == config.GAME_STATE_START:
                        self._start_game()
                    elif self.game_state == config.GAME_STATE_GAME_OVER:
                        self._reset_and_start()
                        
        return running
        
    def update_game_logic(self, current_time):
        keys = pygame.key.get_pressed()
        self.player.move(keys)
        
        self.enemy_manager.spawn_enemy(current_time, self.player.rect)
        self.enemy_manager.update(self.player.rect)
        
        self.powerup_manager.spawn_powerup(current_time)
        self.powerup_manager.update(current_time)
        
        powerup_collision = self.powerup_manager.check_collision(self.player.rect, current_time)
        
        if not self.powerup_manager.is_invincible_active():
            if self.enemy_manager.check_collision(self.player.rect):
                self.data_manager.record_game(self.score, self.level_manager.current_level)
                self.game_state = config.GAME_STATE_GAME_OVER
                
        self.elapsed_time = (current_time - self.start_time) // 1000
        
        base_score = self.elapsed_time
        score_multiplier = self.powerup_manager.get_score_multiplier()
        self.score = base_score * score_multiplier
        
        self.level_manager.check_level_up(self.elapsed_time, self.score)
        
    def run(self):
        running = True
        
        while running:
            current_time = pygame.time.get_ticks()
            
            running = self.handle_events(running, current_time)
            
            if self.game_state == config.GAME_STATE_START:
                self.draw_start_screen()
                
            elif self.game_state == config.GAME_STATE_RUNNING:
                self.update_game_logic(current_time)
                self.draw_running_screen(current_time)
                
            elif self.game_state == config.GAME_STATE_PAUSE:
                self.draw_pause_screen()
                
            elif self.game_state == config.GAME_STATE_GAME_OVER:
                self.draw_game_over_screen()
                
            config.clock.tick(config.FPS)
            
        pygame.quit()
        sys.exit()


if __name__ == "__main__":
    game = Game()
    game.run()
