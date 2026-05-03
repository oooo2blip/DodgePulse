import pygame
import sys
import config
from ecs import World, SkillComponent
from event_bus import event_bus, EventTypes, emit
from config_loader import config_loader, load_configs
from systems import (
    PlayerSystem, EnemySystem, PowerUpSystem, RenderSystem,
    CollisionSystem, AugmentSystem, WaveSystem
)
from ui_new import (
    AugmentSelectionUI, BuildDisplayUI, SkillCooldownDisplay, 
    HUDDisplay, get_chinese_font
)
from animation import ScrollBackground, BlinkAnimation
from data_manager import DataManager


class GameState:
    START = "START"
    RUNNING = "RUNNING"
    PAUSE = "PAUSE"
    AUGMENT_SELECT = "AUGMENT_SELECT"
    GAME_OVER = "GAME_OVER"


class Game:
    def __init__(self):
        load_configs()
        
        self.world = World()
        
        self.player_system = self.world.add_system(PlayerSystem(self.world))
        self.enemy_system = self.world.add_system(EnemySystem(self.world))
        self.powerup_system = self.world.add_system(PowerUpSystem(self.world))
        self.render_system = self.world.add_system(RenderSystem(self.world))
        self.collision_system = self.world.add_system(CollisionSystem(self.world))
        self.augment_system = self.world.add_system(AugmentSystem(self.world))
        self.wave_system = self.world.add_system(WaveSystem(self.world))
        
        self.data_manager = DataManager()
        
        self.game_state = GameState.START
        self.score = 0
        self.current_level = 1
        self.start_time = 0
        self.elapsed_time = 0
        self.dt = 0
        self.last_frame_time = 0
        
        self.font_large = get_chinese_font(74)
        self.font_medium = get_chinese_font(48)
        self.font_small = get_chinese_font(36)
        self.font_tiny = get_chinese_font(24)
        
        self.scroll_bg = ScrollBackground()
        self.blink_animation = BlinkAnimation()
        
        self.augment_ui = AugmentSelectionUI()
        self.build_ui = BuildDisplayUI()
        self.skill_display = SkillCooldownDisplay()
        self.hud_display = HUDDisplay()
        
        self._setup_event_listeners()
        self._create_buttons()
    
    def _setup_event_listeners(self):
        event_bus.subscribe(EventTypes.PLAYER_DEATH, self._on_player_death)
        event_bus.subscribe(EventTypes.AUGMENT_SHOW_OPTIONS, self._on_augment_show)
        event_bus.subscribe(EventTypes.LEVEL_UP, self._on_level_up)
        event_bus.subscribe(EventTypes.BOSS_DEFEAT, self._on_boss_defeat)
    
    def _create_buttons(self):
        from ui import Button
        self.buttons = {}
        
        btn_width = 200
        btn_height = 50
        center_x = config.SCREEN_WIDTH // 2 - btn_width // 2
        
        self.buttons["start"] = Button(
            center_x, int(config.SCREEN_HEIGHT * 0.82),
            btn_width, btn_height,
            "开始游戏", self.font_small,
            callback=self._start_game
        )
        
        self.buttons["restart"] = Button(
            center_x, int(config.SCREEN_HEIGHT * 0.85),
            btn_width, btn_height,
            "重新开始", self.font_small,
            callback=self._reset_and_start
        )
        
        self.buttons["quit"] = Button(
            center_x, int(config.SCREEN_HEIGHT * 0.92),
            btn_width, btn_height,
            "退出游戏", self.font_small,
            callback=self._quit_game
        )
    
    def _start_game(self):
        self.game_state = GameState.RUNNING
        self.start_time = pygame.time.get_ticks()
        self.reset_game()
    
    def _reset_and_start(self):
        self.reset_game()
        self.game_state = GameState.RUNNING
        self.start_time = pygame.time.get_ticks()
    
    def _quit_game(self):
        pygame.quit()
        sys.exit()
    
    def _on_player_death(self, event):
        self.data_manager.record_game(self.score, self.current_level)
        self.game_state = GameState.GAME_OVER
    
    def _on_augment_show(self, event):
        if self.game_state == GameState.RUNNING:
            options = event.data.get("options", [])
            self.augment_ui.show_options(options)
            self.game_state = GameState.AUGMENT_SELECT
    
    def _on_level_up(self, event):
        self.current_level = event.data.get("level", self.current_level + 1)
        self.wave_system.set_level(self.current_level)
    
    def _on_boss_defeat(self, event):
        score = event.data.get("score", 500)
        self.score += score
    
    def reset_game(self):
        self.world = World()
        
        self.player_system = self.world.add_system(PlayerSystem(self.world))
        self.enemy_system = self.world.add_system(EnemySystem(self.world))
        self.powerup_system = self.world.add_system(PowerUpSystem(self.world))
        self.render_system = self.world.add_system(RenderSystem(self.world))
        self.collision_system = self.world.add_system(CollisionSystem(self.world))
        self.augment_system = self.world.add_system(AugmentSystem(self.world))
        self.wave_system = self.world.add_system(WaveSystem(self.world))
        
        player = self.player_system.create_player()
        player_id = player.id
        
        self.enemy_system.set_player_id(player_id)
        self.powerup_system.set_player_id(player_id)
        self.render_system.set_player_id(player_id)
        self.collision_system.set_player_id(player_id)
        self.augment_system.set_player_id(player_id)
        self.wave_system.set_player_id(player_id)
        
        self.score = 0
        self.current_level = 1
        self.elapsed_time = 0
        self.augment_system.reset()
        self.wave_system.set_level(1)
        
        self.augment_ui.hide()
        
        level_data = config_loader.get_level_data(self.current_level)
        if level_data:
            self.hud_display.update(
                self.score, self.current_level, 
                level_data.get("name", "入门"),
                tuple(level_data.get("color", (100, 200, 100)))
            )
    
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
                      config.SCREEN_WIDTH // 2, int(config.SCREEN_HEIGHT * 0.50))
        
        self.draw_text("方向键 / WASD: 移动", self.font_tiny, (200, 200, 200),
                      config.SCREEN_WIDTH // 2, int(config.SCREEN_HEIGHT * 0.56))
        self.draw_text("空格键: 冲刺", self.font_tiny, (200, 200, 200),
                      config.SCREEN_WIDTH // 2, int(config.SCREEN_HEIGHT * 0.60))
        self.draw_text("Shift键: 护盾", self.font_tiny, (200, 200, 200),
                      config.SCREEN_WIDTH // 2, int(config.SCREEN_HEIGHT * 0.64))
        self.draw_text("ESC: 暂停游戏", self.font_tiny, (200, 200, 200),
                      config.SCREEN_WIDTH // 2, int(config.SCREEN_HEIGHT * 0.68))
        
        self.draw_text("收集金色=无敌 | 蓝色=减速 | 粉色=双倍得分 | 绿色=恢复", self.font_tiny, 
                      (150, 150, 150),
                      config.SCREEN_WIDTH // 2, int(config.SCREEN_HEIGHT * 0.76))
        
        if self.blink_animation.update():
            self.draw_text("准备开始...", self.font_small, (0, 255, 0),
                          config.SCREEN_WIDTH // 2, int(config.SCREEN_HEIGHT * 0.82))
                          
        mouse_pos = pygame.mouse.get_pos()
        self.buttons["start"].is_hovered = self.buttons["start"].rect.collidepoint(mouse_pos)
        self.buttons["start"].draw(config.screen)
        
        pygame.display.flip()
    
    def draw_running_screen(self, current_time: int):
        self.scroll_bg.update()
        
        level_data = config_loader.get_level_data(self.current_level)
        if level_data:
            level_color = tuple(level_data.get("color", (30, 30, 30)))
            bg_color = (
                config.BG_COLOR[0] + (level_color[0] - config.BG_COLOR[0]) // 4,
                config.BG_COLOR[1] + (level_color[1] - config.BG_COLOR[1]) // 4,
                config.BG_COLOR[2] + (level_color[2] - config.BG_COLOR[2]) // 4
            )
        else:
            bg_color = config.BG_COLOR
        
        self.scroll_bg.draw(base_color=bg_color)
        
        self.render_system.render()
        
        self.hud_display.draw(config.screen)
        
        player = self.player_system.get_player()
        if player:
            skill_comp = player.get_component(SkillComponent)
            if skill_comp:
                self.skill_display.update_skills(skill_comp.skills)
                self.skill_display.draw(config.screen)
        
        wave = self.wave_system.get_current_wave()
        total_waves = self.wave_system.get_total_waves()
        if wave > 0:
            wave_text = f"波次 {wave}/{total_waves}"
            wave_surface = self.font_tiny.render(wave_text, True, (200, 200, 200))
            wave_rect = wave_surface.get_rect(centerx=config.SCREEN_WIDTH // 2, top=10)
            config.screen.blit(wave_surface, wave_rect)
        
        pygame.display.flip()
    
    def draw_augment_select_screen(self):
        self.scroll_bg.draw()
        self.render_system.render()
        
        mouse_pos = pygame.mouse.get_pos()
        self.augment_ui.update(mouse_pos)
        self.augment_ui.draw(config.screen)
        
        pygame.display.flip()
    
    def draw_pause_screen(self):
        self.scroll_bg.draw()
        self.render_system.render()
        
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
        
        pygame.display.flip()
    
    def draw_game_over_screen(self):
        self.scroll_bg.draw()
        
        self.draw_text("游戏结束", self.font_large, (255, 0, 0),
                      config.SCREEN_WIDTH // 2, int(config.SCREEN_HEIGHT * 0.10))
                      
        is_new_record = self.score >= self.data_manager.get_high_score() and self.score > 0
        score_color = (255, 215, 0) if is_new_record else (255, 255, 0)
        
        if is_new_record:
            self.draw_text("🎉 新纪录! 🎉", self.font_medium, (255, 215, 0),
                          config.SCREEN_WIDTH // 2, int(config.SCREEN_HEIGHT * 0.20))
        
        self.draw_text(f"最终得分", self.font_small, (200, 200, 200),
                      config.SCREEN_WIDTH // 2, int(config.SCREEN_HEIGHT * 0.28))
        self.draw_text(f"{self.score}", self.font_large, score_color,
                      config.SCREEN_WIDTH // 2, int(config.SCREEN_HEIGHT * 0.34))
        
        stats = self.data_manager.get_stats_dict()
        
        self.draw_text("━━━━━━━━━━", self.font_medium, (100, 100, 100),
                      config.SCREEN_WIDTH // 2, int(config.SCREEN_HEIGHT * 0.42))
        
        augments = self.augment_system.get_player_augments()
        if augments:
            self.build_ui.set_build_data(augments, self.score, self.current_level)
            self.build_ui.draw(config.screen, y_offset=-50)
        else:
            self.draw_text(f"历史最高分", self.font_tiny, (180, 180, 180),
                          config.SCREEN_WIDTH // 4, int(config.SCREEN_HEIGHT * 0.50))
            self.draw_text(f"{stats['high_score']}", self.font_medium, config.UI_HIGHLIGHT_COLOR,
                          config.SCREEN_WIDTH // 4, int(config.SCREEN_HEIGHT * 0.56))
            
            self.draw_text(f"到达关卡", self.font_tiny, (180, 180, 180),
                          config.SCREEN_WIDTH * 3 // 4, int(config.SCREEN_HEIGHT * 0.50))
            self.draw_text(f"{self.current_level}", self.font_medium, 
                          (255, 100, 100),
                          config.SCREEN_WIDTH * 3 // 4, int(config.SCREEN_HEIGHT * 0.56))
        
        if self.blink_animation.update():
            self.draw_text("选择下方选项继续", self.font_small, (0, 255, 0),
                          config.SCREEN_WIDTH // 2, int(config.SCREEN_HEIGHT * 0.80))
                          
        mouse_pos = pygame.mouse.get_pos()
        self.buttons["restart"].is_hovered = self.buttons["restart"].rect.collidepoint(mouse_pos)
        self.buttons["quit"].is_hovered = self.buttons["quit"].rect.collidepoint(mouse_pos)
        
        self.buttons["restart"].draw(config.screen)
        self.buttons["quit"].draw(config.screen)
        
        pygame.display.flip()
    
    def handle_events(self, running: bool, current_time: int):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
                
            if event.type == pygame.MOUSEBUTTONDOWN:
                mouse_pos = pygame.mouse.get_pos()
                
                if self.game_state == GameState.START:
                    if self.buttons["start"].handle_event(event, mouse_pos):
                        pass
                        
                elif self.game_state == GameState.GAME_OVER:
                    if self.buttons["restart"].handle_event(event, mouse_pos):
                        pass
                    if self.buttons["quit"].handle_event(event, mouse_pos):
                        pass
                
                elif self.game_state == GameState.AUGMENT_SELECT:
                    selected = self.augment_ui.handle_click(mouse_pos)
                    if selected is not None:
                        self.augment_system.select_augment(selected)
                        self.game_state = GameState.RUNNING
                        
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    if self.game_state == GameState.RUNNING:
                        self.game_state = GameState.PAUSE
                    elif self.game_state == GameState.PAUSE:
                        self.game_state = GameState.RUNNING
                        
                if event.key == pygame.K_SPACE:
                    if self.game_state == GameState.START:
                        self._start_game()
                    elif self.game_state == GameState.GAME_OVER:
                        self._reset_and_start()
                
                if self.game_state == GameState.AUGMENT_SELECT:
                    selected = self.augment_ui.handle_key(event.key)
                    if selected is not None:
                        self.augment_system.select_augment(selected)
                        self.game_state = GameState.RUNNING
                        
        return running
    
    def update_game_logic(self, current_time: int):
        self.dt = current_time - self.last_frame_time
        self.last_frame_time = current_time
        
        self.elapsed_time = (current_time - self.start_time) // 1000
        
        self.world.update(self.dt, current_time)
        
        self.powerup_system.try_spawn(current_time)
        
        self._check_level_up()
        
        base_score = self.elapsed_time
        score_multiplier = self.augment_system.get_score_multiplier()
        self.score = int(base_score * score_multiplier)
        
        level_data = config_loader.get_level_data(self.current_level)
        if level_data:
            self.hud_display.update(
                self.score, self.current_level,
                level_data.get("name", "入门"),
                tuple(level_data.get("color", (100, 200, 100)))
            )
        
        event_bus.process()
    
    def _check_level_up(self):
        levels_config = config_loader.get_config("levels")
        if not levels_config:
            return
        
        level_list = levels_config.get("levels", [])
        use_time_threshold = levels_config.get("global_settings", {}).get("use_time_threshold", True)
        
        previous_level = self.current_level
        
        for i, level_data in enumerate(reversed(level_list)):
            threshold_time = level_data.get("threshold_time", 0)
            threshold_score = level_data.get("threshold_score", 0)
            
            if use_time_threshold:
                if self.elapsed_time >= threshold_time:
                    new_level = len(level_list) - i
                    break
            else:
                if self.score >= threshold_score:
                    new_level = len(level_list) - i
                    break
        else:
            new_level = 1
        
        if new_level > len(level_list):
            new_level = len(level_list)
        
        if new_level > self.current_level:
            self.current_level = new_level
            self.wave_system.set_level(self.current_level)
            emit(EventTypes.LEVEL_UP, {
                "level": self.current_level,
                "previous_level": previous_level
            })
    
    def run(self):
        running = True
        
        while running:
            current_time = pygame.time.get_ticks()
            
            running = self.handle_events(running, current_time)
            
            if self.game_state == GameState.START:
                self.draw_start_screen()
                
            elif self.game_state == GameState.RUNNING:
                self.update_game_logic(current_time)
                self.draw_running_screen(current_time)
                
            elif self.game_state == GameState.AUGMENT_SELECT:
                self.draw_augment_select_screen()
                
            elif self.game_state == GameState.PAUSE:
                self.draw_pause_screen()
                
            elif self.game_state == GameState.GAME_OVER:
                self.draw_game_over_screen()
                
            config.clock.tick(config.FPS)
            
        pygame.quit()
        sys.exit()


if __name__ == "__main__":
    game = Game()
    game.run()
