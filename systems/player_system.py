import pygame
import config
from ecs import System, World, Entity, PositionComponent, VelocityComponent, SizeComponent, HealthComponent, InputComponent, RenderComponent, AugmentComponent, SkillComponent
from event_bus import EventTypes, emit
from config_loader import config_loader


class PlayerSystem(System):
    def __init__(self, world: World):
        super().__init__(world)
        self._player_id: str = ""
        
    def create_player(self) -> Entity:
        base_speed = config_loader.get_global_setting("player_base_speed", config.PLAYER_SPEED)
        base_health = config_loader.get_global_setting("player_base_health", 100.0)
        player_size = config_loader.get_global_setting("player_size", config.PLAYER_SIZE)
        
        player = self.world.create_entity("player")
        player.add_tag("player")
        
        start_x = config.SCREEN_WIDTH // 2 - player_size // 2
        start_y = config.SCREEN_HEIGHT - player_size - 20
        
        player.add_component(PositionComponent(start_x, start_y))
        player.add_component(VelocityComponent(0, 0, base_speed))
        player.add_component(SizeComponent(player_size, player_size))
        player.add_component(HealthComponent(base_health, base_health))
        player.add_component(InputComponent())
        player.add_component(RenderComponent(render_type="player", layer=10))
        player.add_component(AugmentComponent())
        player.add_component(SkillComponent())
        
        self._player_id = player.id
        self.world.register_entity_components(player)
        
        return player
    
    def get_player(self) -> Entity:
        return self.world.get_entity(self._player_id)
    
    def update(self, dt: float, current_time: int):
        player = self.get_player()
        if not player or not player.active:
            return
        
        pos = player.get_component(PositionComponent)
        vel = player.get_component(VelocityComponent)
        size = player.get_component(SizeComponent)
        health = player.get_component(HealthComponent)
        input_comp = player.get_component(InputComponent)
        skill_comp = player.get_component(SkillComponent)
        
        if not all([pos, vel, size, health, input_comp, skill_comp]):
            return
        
        keys = pygame.key.get_pressed()
        self._update_input(input_comp, keys)
        self._update_skills(skill_comp, dt, current_time)
        self._update_player_velocity(player, pos, vel, size, skill_comp)
        self._update_health(health, dt, player)
        
    def _update_input(self, input_comp: InputComponent, keys):
        for key in [pygame.K_LEFT, pygame.K_RIGHT, pygame.K_UP, pygame.K_DOWN,
                    pygame.K_a, pygame.K_d, pygame.K_w, pygame.K_s,
                    pygame.K_SPACE, pygame.K_LSHIFT, pygame.K_RSHIFT]:
            was_pressed = input_comp.key_pressed.get(key, False)
            is_pressed = keys[key]
            input_comp.key_just_pressed[key] = is_pressed and not was_pressed
            input_comp.key_pressed[key] = is_pressed
    
    def _update_skills(self, skill_comp: SkillComponent, dt: float, current_time: int):
        player = self.get_player()
        if not player:
            return
        
        input_comp = player.get_component(InputComponent)
        augment_comp = player.get_component(AugmentComponent)
        
        for skill_name, skill in skill_comp.skills.items():
            if skill["current_cooldown"] > 0:
                skill["current_cooldown"] -= dt
                if skill["current_cooldown"] <= 0:
                    skill["current_cooldown"] = 0
                    emit(EventTypes.PLAYER_SKILL_COOLDOWN_END, {"skill": skill_name})
            
            if skill["active"]:
                skill["remaining_duration"] -= dt
                if skill["remaining_duration"] <= 0:
                    skill["active"] = False
                    skill["remaining_duration"] = 0
                    if skill_name == "shield":
                        health_comp = player.get_component(HealthComponent)
                        if health_comp:
                            health_comp.invulnerable = False
        
        if input_comp:
            if input_comp.key_just_pressed.get(pygame.K_SPACE, False):
                self._activate_dash(skill_comp, augment_comp)
            
            if input_comp.key_just_pressed.get(pygame.K_LSHIFT, False) or input_comp.key_just_pressed.get(pygame.K_RSHIFT, False):
                self._activate_shield(skill_comp, augment_comp, player)
    
    def _activate_dash(self, skill_comp: SkillComponent, augment_comp: AugmentComponent):
        dash = skill_comp.skills.get("dash", {})
        if dash.get("current_cooldown", 0) > 0:
            return
        
        cooldown = dash.get("cooldown", 3000.0)
        if augment_comp:
            cooldown *= augment_comp.effects.get("dash_cooldown_multiplier", 1.0)
        
        dash["active"] = True
        dash["remaining_duration"] = dash.get("duration", 200.0)
        dash["current_cooldown"] = cooldown
        
        emit(EventTypes.PLAYER_SKILL_USE, {"skill": "dash"})
        emit(EventTypes.PLAYER_SKILL_COOLDOWN_START, {"skill": "dash", "cooldown": cooldown})
    
    def _activate_shield(self, skill_comp: SkillComponent, augment_comp: AugmentComponent, player: Entity):
        shield = skill_comp.skills.get("shield", {})
        if shield.get("current_cooldown", 0) > 0:
            return
        
        duration = shield.get("duration", 2000.0)
        if augment_comp:
            duration *= augment_comp.effects.get("shield_duration_multiplier", 1.0)
        
        shield["active"] = True
        shield["remaining_duration"] = duration
        shield["current_cooldown"] = shield.get("cooldown", 8000.0)
        
        health_comp = player.get_component(HealthComponent)
        if health_comp:
            health_comp.invulnerable = True
        
        emit(EventTypes.PLAYER_SKILL_USE, {"skill": "shield"})
        emit(EventTypes.PLAYER_SKILL_COOLDOWN_START, {"skill": "shield", "cooldown": shield.get("cooldown", 8000.0)})
    
    def _update_player_velocity(self, player: Entity, pos: PositionComponent, vel: VelocityComponent, size: SizeComponent, skill_comp: SkillComponent):
        augment_comp = player.get_component(AugmentComponent)
        input_comp = player.get_component(InputComponent)
        
        move_x = 0
        move_y = 0
        base_speed = vel.base_speed
        
        if augment_comp:
            base_speed *= (1 + augment_comp.move_speed_bonus)
        
        dash = skill_comp.skills.get("dash", {})
        if dash.get("active", False):
            base_speed *= dash.get("speed_multiplier", 3.0)
        
        if input_comp:
            keys = input_comp.key_pressed
            if keys.get(pygame.K_LEFT, False) or keys.get(pygame.K_a, False):
                move_x = -1
            if keys.get(pygame.K_RIGHT, False) or keys.get(pygame.K_d, False):
                move_x = 1
            if keys.get(pygame.K_UP, False) or keys.get(pygame.K_w, False):
                move_y = -1
            if keys.get(pygame.K_DOWN, False) or keys.get(pygame.K_s, False):
                move_y = 1
        
        if move_x != 0 and move_y != 0:
            move_x *= 0.707
            move_y *= 0.707
        
        new_x = pos.x + move_x * base_speed
        new_y = pos.y + move_y * base_speed
        
        size_multiplier = 1.0
        if augment_comp:
            size_multiplier = augment_comp.effects.get("player_size_multiplier", 1.0)
        
        actual_width = size.width * size_multiplier
        actual_height = size.height * size_multiplier
        
        new_x = max(0, min(config.SCREEN_WIDTH - actual_width, new_x))
        new_y = max(0, min(config.SCREEN_HEIGHT - actual_height, new_y))
        
        pos.x = new_x
        pos.y = new_y
    
    def _update_health(self, health: HealthComponent, dt: float, player: Entity):
        if health.auto_heal_rate > 0:
            health.auto_heal_timer += dt
            if health.auto_heal_timer >= 5000:
                health.auto_heal_timer = 0
                heal_amount = health.max_health * health.auto_heal_rate
                if health.current_health < health.max_health:
                    health.current_health = min(health.max_health, health.current_health + heal_amount)
                    emit(EventTypes.PLAYER_HEAL, {"amount": heal_amount, "current_health": health.current_health})
        
        if health.invulnerable_timer > 0:
            health.invulnerable_timer -= dt
            if health.invulnerable_timer <= 0:
                health.invulnerable = False
                health.invulnerable_timer = 0
        
        if health.current_health <= 0:
            emit(EventTypes.PLAYER_DEATH, {})
            player.destroy()
