import pygame
import math
import config
from ecs import System, World, Entity, PositionComponent, VelocityComponent, SizeComponent, ColorComponent, HealthComponent, RenderComponent, EnemyComponent, PowerUpComponent, BossComponent, AugmentComponent, SkillComponent
from event_bus import EventTypes


class RenderSystem(System):
    def __init__(self, world: World):
        super().__init__(world)
        self._screen = config.screen
        self._layers: dict = {}
        self._player_id: str = ""
        
    def set_player_id(self, player_id: str):
        self._player_id = player_id
    
    def update(self, dt: float, current_time: int):
        pass
    
    def render(self):
        self._layers.clear()
        
        entities = self.world.get_entities_with_components(RenderComponent)
        for entity in entities:
            if not entity.active:
                continue
            
            render_comp = entity.get_component(RenderComponent)
            if not render_comp or not render_comp.visible:
                continue
            
            layer = render_comp.layer
            if layer not in self._layers:
                self._layers[layer] = []
            self._layers[layer].append((entity, render_comp))
        
        for layer in sorted(self._layers.keys()):
            for entity, render_comp in self._layers[layer]:
                self._render_entity(entity, render_comp)
    
    def _render_entity(self, entity: Entity, render_comp: RenderComponent):
        pos = entity.get_component(PositionComponent)
        size = entity.get_component(SizeComponent)
        color = entity.get_component(ColorComponent)
        health = entity.get_component(HealthComponent)
        
        if not all([pos, size]):
            return
        
        render_type = render_comp.render_type
        
        if render_type == "player":
            self._render_player(entity, pos, size, color, health, render_comp)
        elif render_type == "enemy":
            self._render_enemy(entity, pos, size, color, render_comp)
        elif render_type == "boss":
            self._render_boss(entity, pos, size, color, health, render_comp)
        elif render_type == "powerup":
            self._render_powerup(entity, pos, size, color, render_comp)
    
    def _render_player(self, entity: Entity, pos: PositionComponent, size: SizeComponent, 
                        color: ColorComponent, health: HealthComponent, render_comp: RenderComponent):
        augment = entity.get_component(AugmentComponent)
        size_multiplier = 1.0
        if augment:
            size_multiplier = augment.effects.get("player_size_multiplier", 1.0)
        
        render_comp.animation_scale += 0.01 * render_comp.animation_direction
        if render_comp.animation_scale > 1.05 or render_comp.animation_scale < 0.95:
            render_comp.animation_direction *= -1
        
        base_scale = render_comp.animation_scale * size_multiplier
        actual_width = int(size.width * base_scale)
        actual_height = int(size.height * base_scale)
        
        offset_x = (size.width - actual_width) // 2
        offset_y = (size.height - actual_height) // 2
        
        player_rect = pygame.Rect(
            pos.x + offset_x,
            pos.y + offset_y,
            actual_width,
            actual_height
        )
        
        is_invincible = health and health.invulnerable
        
        if is_invincible:
            player_color = config.PLAYER_INVINCIBLE_COLOR
            inner_color = (215, 180, 0)
        else:
            player_color = config.PLAYER_COLOR
            inner_color = (0, 200, 0)
        
        pygame.draw.rect(self._screen, player_color, player_rect)
        pygame.draw.rect(self._screen, inner_color, player_rect.inflate(-4, -4))
        
        if is_invincible:
            pygame.draw.rect(self._screen, (255, 255, 255), player_rect, 3)
        
        skill_comp = entity.get_component(SkillComponent)
        if skill_comp:
            shield = skill_comp.skills.get("shield", {})
            if shield.get("active", False):
                pygame.draw.rect(self._screen, (0, 255, 255), player_rect.inflate(10, 10), 3)
        
        self._render_player_health_bar(health, pos, size)
    
    def _render_player_health_bar(self, health: HealthComponent, pos: PositionComponent, size: SizeComponent):
        if not health:
            return
        
        bar_width = size.width
        bar_height = 6
        bar_x = pos.x
        bar_y = pos.y - 15
        
        background_rect = pygame.Rect(bar_x, bar_y, bar_width, bar_height)
        pygame.draw.rect(self._screen, (50, 50, 50), background_rect)
        
        health_pct = health.current_health / health.max_health
        health_width = int(bar_width * health_pct)
        
        if health_pct > 0.6:
            health_color = (0, 255, 0)
        elif health_pct > 0.3:
            health_color = (255, 255, 0)
        else:
            health_color = (255, 0, 0)
        
        health_rect = pygame.Rect(bar_x, bar_y, health_width, bar_height)
        pygame.draw.rect(self._screen, health_color, health_rect)
        
        pygame.draw.rect(self._screen, (100, 100, 100), background_rect, 1)
    
    def _render_enemy(self, entity: Entity, pos: PositionComponent, size: SizeComponent,
                       color: ColorComponent, render_comp: RenderComponent):
        center_x = int(pos.x + size.width // 2)
        center_y = int(pos.y + size.height // 2)
        radius = int(size.width // 2 * render_comp.animation_scale)
        
        render_comp.animation_scale += config.ANIMATION_PULSE_SPEED * render_comp.animation_direction
        if render_comp.animation_scale > 1.05 or render_comp.animation_scale < 0.95:
            render_comp.animation_direction *= -1
        
        pygame.draw.circle(self._screen, color.color, (center_x, center_y), radius)
        
        inner_color = tuple(max(0, c - 55) for c in color.color)
        pygame.draw.circle(self._screen, inner_color, (center_x, center_y), max(1, radius - 3))
        
        enemy_comp = entity.get_component(EnemyComponent)
        if enemy_comp and enemy_comp.enemy_type == "tracking":
            pygame.draw.circle(self._screen, (255, 255, 0), (center_x, center_y), max(1, radius // 3))
    
    def _render_boss(self, entity: Entity, pos: PositionComponent, size: SizeComponent,
                      color: ColorComponent, health: HealthComponent, render_comp: RenderComponent):
        center_x = int(pos.x + size.width // 2)
        center_y = int(pos.y + size.height // 2)
        radius = int(size.width // 2)
        
        render_comp.animation_scale += 0.005 * render_comp.animation_direction
        if render_comp.animation_scale > 1.1 or render_comp.animation_scale < 0.9:
            render_comp.animation_direction *= -1
        
        actual_radius = int(radius * render_comp.animation_scale)
        
        pygame.draw.circle(self._screen, color.color, (center_x, center_y), actual_radius)
        
        inner_color = tuple(max(0, c - 30) for c in color.color)
        pygame.draw.circle(self._screen, inner_color, (center_x, center_y), max(1, actual_radius - 8))
        
        core_color = (255, 255, 255)
        pygame.draw.circle(self._screen, core_color, (center_x, center_y), max(1, actual_radius // 3))
        
        self._render_boss_health_bar(health, size)
        
        boss_comp = entity.get_component(BossComponent)
        if boss_comp:
            self._render_boss_phase(boss_comp, size)
    
    def _render_boss_health_bar(self, health: HealthComponent, size: SizeComponent):
        if not health:
            return
        
        bar_width = config.SCREEN_WIDTH - 100
        bar_height = 20
        bar_x = 50
        bar_y = config.SCREEN_HEIGHT - 50
        
        background_rect = pygame.Rect(bar_x, bar_y, bar_width, bar_height)
        pygame.draw.rect(self._screen, (30, 30, 30), background_rect)
        
        health_pct = health.current_health / health.max_health
        health_width = int(bar_width * health_pct)
        
        health_color = (255, 50, 50)
        health_rect = pygame.Rect(bar_x, bar_y, health_width, bar_height)
        pygame.draw.rect(self._screen, health_color, health_rect)
        
        pygame.draw.rect(self._screen, (200, 200, 200), background_rect, 2)
        
        from main import get_chinese_font
        font = get_chinese_font(16)
        text = f"Boss: {int(health.current_health)}/{int(health.max_health)}"
        text_surface = font.render(text, True, (255, 255, 255))
        text_rect = text_surface.get_rect(centerx=config.SCREEN_WIDTH // 2, top=bar_y - 25)
        self._screen.blit(text_surface, text_rect)
    
    def _render_boss_phase(self, boss_comp: BossComponent, size: SizeComponent):
        from main import get_chinese_font
        font = get_chinese_font(14)
        text = f"阶段 {boss_comp.phase}/{boss_comp.max_phases}"
        text_surface = font.render(text, True, (255, 200, 0))
        text_rect = text_surface.get_rect(centerx=config.SCREEN_WIDTH // 2, top=config.SCREEN_HEIGHT - 80)
        self._screen.blit(text_surface, text_rect)
    
    def _render_powerup(self, entity: Entity, pos: PositionComponent, size: SizeComponent,
                         color: ColorComponent, render_comp: RenderComponent):
        center_x = int(pos.x + size.width // 2)
        center_y = int(pos.y + size.height // 2)
        radius = int(size.width // 2 * render_comp.animation_scale)
        
        pygame.draw.circle(self._screen, color.color, (center_x, center_y), radius)
        pygame.draw.circle(self._screen, (255, 255, 255), (center_x, center_y), radius, 2)
        
        powerup_comp = entity.get_component(PowerUpComponent)
        if powerup_comp:
            self._draw_powerup_symbol(center_x, center_y, radius, powerup_comp, color)
    
    def _draw_powerup_symbol(self, center_x: int, center_y: int, radius: int, 
                              powerup_comp: PowerUpComponent, color: ColorComponent):
        symbol_color = (255, 255, 255)
        inner_radius = radius // 2
        
        if powerup_comp.powerup_type == "invincible":
            for i in range(5):
                angle = powerup_comp.animation_angle + i * (6.28 / 5)
                x = center_x + int(inner_radius * 0.7 * math.cos(angle))
                y = center_y + int(inner_radius * 0.7 * math.sin(angle))
                pygame.draw.circle(self._screen, symbol_color, (x, y), 3)
        
        elif powerup_comp.powerup_type == "slow":
            pygame.draw.rect(self._screen, symbol_color, (center_x - 4, center_y - 8, 8, 16), 2)
            pygame.draw.circle(self._screen, symbol_color, (center_x, center_y - 10), 2)
        
        elif powerup_comp.powerup_type == "score":
            pygame.draw.polygon(
                self._screen,
                symbol_color,
                [
                    (center_x, center_y - inner_radius // 2),
                    (center_x + inner_radius // 2, center_y),
                    (center_x, center_y + inner_radius // 2),
                    (center_x - inner_radius // 2, center_y)
                ],
                2
            )
        
        elif powerup_comp.powerup_type == "heal":
            pygame.draw.rect(self._screen, symbol_color, (center_x - 6, center_y - 2, 12, 4))
            pygame.draw.rect(self._screen, symbol_color, (center_x - 2, center_y - 6, 4, 12))
        
        elif powerup_comp.powerup_type == "magnet":
            pygame.draw.polygon(
                self._screen,
                symbol_color,
                [
                    (center_x, center_y - inner_radius),
                    (center_x + inner_radius, center_y),
                    (center_x + inner_radius // 2, center_y + inner_radius),
                    (center_x - inner_radius // 2, center_y + inner_radius),
                    (center_x - inner_radius, center_y)
                ],
                2
            )
