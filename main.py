import pygame
import sys
import config
from player import Player
from enemy import EnemyManager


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
        self.score = 0
        self.start_time = 0
        self.game_state = "START"
        self.font_large = get_chinese_font(74)
        self.font_medium = get_chinese_font(48)
        self.font_small = get_chinese_font(36)

    def draw_text(self, text, font, color, x, y, center=True):
        text_surface = font.render(text, True, color)
        text_rect = text_surface.get_rect()
        if center:
            text_rect.center = (x, y)
        else:
            text_rect.topleft = (x, y)
        config.screen.blit(text_surface, text_rect)

    def draw_start_screen(self):
        config.screen.fill(config.BG_COLOR)
        self.draw_text("DODGE PULSE", self.font_large, (0, 255, 255), 
                       config.SCREEN_WIDTH // 2, config.SCREEN_HEIGHT // 3)
        self.draw_text("躲避脉冲", self.font_medium, config.TEXT_COLOR, 
                       config.SCREEN_WIDTH // 2, config.SCREEN_HEIGHT // 3 + 60)
        self.draw_text("使用方向键移动", self.font_small, config.TEXT_COLOR, 
                       config.SCREEN_WIDTH // 2, config.SCREEN_HEIGHT // 2 + 20)
        self.draw_text("躲避下落的红色敌人", self.font_small, config.TEXT_COLOR, 
                       config.SCREEN_WIDTH // 2, config.SCREEN_HEIGHT // 2 + 60)
        self.draw_text("按 空格键 开始游戏", self.font_medium, (0, 255, 0), 
                       config.SCREEN_WIDTH // 2, config.SCREEN_HEIGHT * 3 // 4)
        pygame.display.flip()

    def draw_game_over_screen(self):
        config.screen.fill(config.BG_COLOR)
        self.draw_text("游戏结束", self.font_large, (255, 0, 0), 
                       config.SCREEN_WIDTH // 2, config.SCREEN_HEIGHT // 3)
        self.draw_text(f"最终得分: {self.score}", self.font_medium, (255, 255, 0), 
                       config.SCREEN_WIDTH // 2, config.SCREEN_HEIGHT // 2)
        self.draw_text("按 空格键 重新开始", self.font_medium, (0, 255, 0), 
                       config.SCREEN_WIDTH // 2, config.SCREEN_HEIGHT * 3 // 4)
        self.draw_text("按 ESC 退出", self.font_small, config.TEXT_COLOR, 
                       config.SCREEN_WIDTH // 2, config.SCREEN_HEIGHT * 3 // 4 + 50)
        pygame.display.flip()

    def reset_game(self):
        self.player = Player()
        self.enemy_manager = EnemyManager()
        self.score = 0
        self.start_time = pygame.time.get_ticks()

    def run(self):
        running = True

        while running:
            current_time = pygame.time.get_ticks()

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False

                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE:
                        running = False

                    if event.key == pygame.K_SPACE:
                        if self.game_state == "START":
                            self.game_state = "PLAYING"
                            self.start_time = current_time
                        elif self.game_state == "GAME_OVER":
                            self.game_state = "PLAYING"
                            self.reset_game()

            if self.game_state == "START":
                self.draw_start_screen()

            elif self.game_state == "PLAYING":
                keys = pygame.key.get_pressed()
                self.player.move(keys)

                self.enemy_manager.spawn_enemy(current_time)
                self.enemy_manager.update()

                if self.enemy_manager.check_collision(self.player.rect):
                    self.game_state = "GAME_OVER"

                elapsed_time = (current_time - self.start_time) // 1000
                self.score = elapsed_time

                config.screen.fill(config.BG_COLOR)

                self.player.draw()
                self.enemy_manager.draw()

                self.draw_text(f"分数: {self.score}", self.font_medium, 
                              config.TEXT_COLOR, 20, 20, center=False)

                pygame.display.flip()

            elif self.game_state == "GAME_OVER":
                self.draw_game_over_screen()

            config.clock.tick(config.FPS)

        pygame.quit()
        sys.exit()


if __name__ == "__main__":
    game = Game()
    game.run()
