import pygame
import random
import math
import config
from ecs import System, World, Entity, PositionComponent, VelocityComponent, SizeComponent, ColorComponent, HealthComponent, RenderComponent, PowerUpComponent, AugmentComponent
from event_bus import EventTypes, emit
from config_loader import config_loader


class PowerUpSystem(System):
    def __init__(self, world: World):
        super().__init__(world)
        self._last_spawn_time = 0
        self._spawn_interval = 8000
        self._player_id: str = ""
        
    def set_player_id(self, player_id: str):
        self._player_id = player_id
    
    def set_spawn_interval(self, interval: int):
        self._spawn_interval = interval
    
    def spawn_powerup(self, powerup_type: str = None) -> Entity:
        powerup_config = config_loader.get_config("powerups")
        if not powerup_config:
            return None
        
        powerup_types = powerup_config.get("powerup_types", {})
        
        if powerup_type is None:
            total_weight = sum(p.get("weight", 0.1) for p in powerup_types.values())
            r = random.uniform(0, total_weight)
            cumulative = 0
            for ptype, pconfig in powerup_types.items():
                cumulative += pconfig.get("weight", 0.1)
                if r <= cumulative:
                    powerup_type = ptype
                    break
        
        if powerup_type not in powerup_types:
            return None
        
        pconfig = powerup_types[powerup_type]
        size = pconfig.get("size", 30)
        speed = pconfig.get("speed", 2)
        duration = pconfig.get("duration", 5000)
        color = tuple(pconfig.get("color", [255, 255, 255]))
        
        x = random.randint(0, config.SCREEN_WIDTH - size)
        
        powerup = self.world.create_entity()
        powerup.add_tag("powerup")
        
        powerup.add_component(PositionComponent(x, -size))
        powerup.add_component(VelocityComponent(0, speed, speed))
        powerup.add_component(SizeComponent(size, size))
        powerup.add_component(ColorComponent(*color))
        powerup.add_component(RenderComponent(render_type="powerup", layer=7))
        powerup.add_component(PowerUpComponent(powerup_type, duration))
        
        powerup_comp = powerup.get_component(PowerUpComponent)
        if powerup_comp:
            powerup_comp.heal_amount = pconfig.get("heal_amount", 0)
        
        self.world.register_entity_components(powerup)
        emit(EventTypes.POWERUP_SPAWN, {"powerup_id": powerup.id, "type": powerup_type})
        
        return powerup
    
    def update(self, dt: float, current_time: int):
        powerups = self.world.get_entities_with_tag("powerup")
        for powerup in powerups:
            if not powerup.active:
                continue
            
            pos = powerup.get_component(PositionComponent)
            vel = powerup.get_component(VelocityComponent)
            powerup_comp = powerup.get_component(PowerUpComponent)
            render_comp = powerup.get_component(RenderComponent)
            
            if not all([pos, vel, powerup_comp]):
                continue
            
            pos.y += vel.base_speed
            
            if powerup_comp and render_comp:
                powerup_comp.animation_angle += 0.1
                if powerup_comp.animation_angle > 6.28:
                    powerup_comp.animation_angle = 0
                
                render_comp.animation_scale += 0.02 * render_comp.animation_direction
                if render_comp.animation_scale > 1.15 or render_comp.animation_scale < 0.85:
                    render_comp.animation_direction *= -1
            
            self._check_magnet_attraction(powerup, pos)
            
            if pos.y > config.SCREEN_HEIGHT:
                self.world.destroy_entity(powerup.id)
    
    def _check_magnet_attraction(self, powerup: Entity, pos: PositionComponent):
        player = self.world.get_entity(self._player_id)
        if not player:
            return
        
        augment_comp = player.get_component(AugmentComponent)
        if not augment_comp:
            return
        
        if not augment_comp.effects.get("magnet_active", False):
            return
        
        player_pos = player.get_component(PositionComponent)
        player_size = player.get_component(SizeComponent)
        
        if not player_pos or not player_size:
            return
        
        player_center_x = player_pos.x + player_size.width // 2
        player_center_y = player_pos.y + player_size.height // 2
        powerup_center_x = pos.x + 30 // 2
        powerup_center_y = pos.y + 30 // 2
        
        dx = player_center_x - powerup_center_x
        dy = player_center_y - powerup_center_y
        distance = math.sqrt(dx * dx + dy * dy)
        
        if distance < 200:
            speed = 5 * (1 - distance / 200)
            if distance > 0:
                pos.x += (dx / distance) * speed
                pos.y += (dy / distance) * speed
    
    def check_collision_with_player(self, powerup: Entity) -> bool:
        player = self.world.get_entity(self._player_id)
        if not player or not player.active:
            return False
        
        player_pos = player.get_component(PositionComponent)
        player_size = player.get_component(SizeComponent)
        powerup_pos = powerup.get_component(PositionComponent)
        powerup_size = powerup.get_component(SizeComponent)
        
        if not all([player_pos, player_size, powerup_pos, powerup_size]):
            return False
        
        player_rect = pygame.Rect(player_pos.x, player_pos.y, player_size.width, player_size.height)
        powerup_rect = pygame.Rect(powerup_pos.x, powerup_pos.y, powerup_size.width, powerup_size.height)
        
        return player_rect.colliderect(powerup_rect)
    
    def activate_powerup(self, powerup: Entity, current_time: int):
        powerup_comp = powerup.get_component(PowerUpComponent)
        if not powerup_comp:
            return
        
        player = self.world.get_entity(self._player_id)
        if not player:
            return
        
        powerup_type = powerup_comp.powerup_type
        
        emit(EventTypes.POWERUP_PICKUP, {"type": powerup_type, "powerup_id": powerup.id})
        
        if powerup_type == "invincible":
            self._activate_invincible(player, powerup_comp, current_time)
        elif powerup_type == "slow":
            self._activate_slow(player, powerup_comp, current_time)
        elif powerup_type == "score":
            self._activate_score_multiplier(player, powerup_comp, current_time)
        elif powerup_type == "heal":
            self._activate_heal(player, powerup_comp)
        elif powerup_type == "magnet":
            self._activate_magnet(player, powerup_comp, current_time)
        
        self.world.destroy_entity(powerup.id)
    
    def _activate_invincible(self, player: Entity, powerup_comp: PowerUpComponent, current_time: int):
        health = player.get_component(HealthComponent)
        if health:
            health.invulnerable = True
            health.invulnerable_timer = powerup_comp.duration
        
        augment = player.get_component(AugmentComponent)
        if augment:
            duration_multiplier = augment.effects.get("invincible_duration_multiplier", 1.0)
            health.invulnerable_timer *= duration_multiplier
        
        emit(EventTypes.POWERUP_ACTIVATE, {
            "type": "invincible",
            "duration": health.invulnerable_timer if health else powerup_comp.duration
        })
    
    def _activate_slow(self, player: Entity, powerup_comp: PowerUpComponent, current_time: int):
        augment = player.get_component(AugmentComponent)
        if augment:
            augment.temporary_effects = augment.temporary_effects if hasattr(augment, 'temporary_effects') else {}
            augment.temporary_effects["slow"] = {
                "multiplier": 0.5,
                "end_time": current_time + powerup_comp.duration
            }
        
        emit(EventTypes.POWERUP_ACTIVATE, {
            "type": "slow",
            "duration": powerup_comp.duration
        })
    
    def _activate_score_multiplier(self, player: Entity, powerup_comp: PowerUpComponent, current_time: int):
        augment = player.get_component(AugmentComponent)
        if augment:
            augment.temporary_effects = augment.temporary_effects if hasattr(augment, 'temporary_effects') else {}
            augment.temporary_effects["score_multiplier"] = {
                "multiplier": 2,
                "end_time": current_time + powerup_comp.duration
            }
        
        emit(EventTypes.POWERUP_ACTIVATE, {
            "type": "score",
            "duration": powerup_comp.duration,
            "multiplier": 2
        })
    
    def _activate_heal(self, player: Entity, powerup_comp: PowerUpComponent):
        health = player.get_component(HealthComponent)
        if health:
            heal_amount = powerup_comp.heal_amount if powerup_comp.heal_amount > 0 else 25
            health.current_health = min(health.max_health, health.current_health + heal_amount)
            emit(EventTypes.PLAYER_HEAL, {
                "amount": heal_amount,
                "current_health": health.current_health
            })
        
        emit(EventTypes.POWERUP_ACTIVATE, {
            "type": "heal",
            "amount": heal_amount if 'heal_amount' in dir() else 25
        })
    
    def _activate_magnet(self, player: Entity, powerup_comp: PowerUpComponent, current_time: int):
        augment = player.get_component(AugmentComponent)
        if augment:
            augment.effects["magnet_active"] = True
            augment.temporary_effects = augment.temporary_effects if hasattr(augment, 'temporary_effects') else {}
            augment.temporary_effects["magnet"] = {
                "end_time": current_time + powerup_comp.duration
            }
        
        emit(EventTypes.POWERUP_ACTIVATE, {
            "type": "magnet",
            "duration": powerup_comp.duration
        })
    
    def try_spawn(self, current_time: int) -> bool:
        powerup_config = config_loader.get_config("powerups")
        if not powerup_config:
            return False
        
        spawn_settings = powerup_config.get("spawn_settings", {})
        interval = spawn_settings.get("interval", 8000)
        chance = spawn_settings.get("chance", 0.7)
        
        if current_time - self._last_spawn_time > interval:
            if random.random() < chance:
                self.spawn_powerup()
                self._last_spawn_time = current_time
                return True
            self._last_spawn_time = current_time
        
        return False
    
    def update_temporary_effects(self, player: Entity, current_time: int):
        augment = player.get_component(AugmentComponent)
        if not augment:
            return
        
        if not hasattr(augment, 'temporary_effects'):
            augment.temporary_effects = {}
        
        for effect_type, effect_data in list(augment.temporary_effects.items()):
            if current_time > effect_data.get("end_time", 0):
                del augment.temporary_effects[effect_type]
                emit(EventTypes.POWERUP_EXPIRE, {"type": effect_type})
                
                if effect_type == "magnet":
                    augment.effects["magnet_active"] = False
