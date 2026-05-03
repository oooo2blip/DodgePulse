import pygame
import config
from ecs import (
    System, World, Entity, 
    PositionComponent, VelocityComponent, SizeComponent, 
    HealthComponent, AugmentComponent, EnemyComponent, PowerUpComponent
)
from event_bus import EventTypes, emit


class CollisionSystem(System):
    def __init__(self, world: World):
        super().__init__(world)
        self._player_id: str = ""
        
    def set_player_id(self, player_id: str):
        self._player_id = player_id
    
    def update(self, dt: float, current_time: int):
        self._check_enemy_collisions()
        self._check_powerup_collisions(current_time)
    
    def _check_enemy_collisions(self):
        player = self.world.get_entity(self._player_id)
        if not player or not player.active:
            return
        
        player_pos = player.get_component(PositionComponent)
        player_size = player.get_component(SizeComponent)
        player_health = player.get_component(HealthComponent)
        player_augment = player.get_component(AugmentComponent)
        
        if not all([player_pos, player_size, player_health]):
            return
        
        if player_health.invulnerable:
            return
        
        size_multiplier = 1.0
        if player_augment:
            size_multiplier = player_augment.effects.get("player_size_multiplier", 1.0)
        
        actual_width = int(player_size.width * size_multiplier)
        actual_height = int(player_size.height * size_multiplier)
        
        player_rect = pygame.Rect(
            player_pos.x + (player_size.width - actual_width) // 2,
            player_pos.y + (player_size.height - actual_height) // 2,
            actual_width,
            actual_height
        )
        
        enemies = self.world.get_entities_with_tag("enemy")
        for enemy in enemies:
            if not enemy.active:
                continue
            
            if enemy.has_tag("boss"):
                if self._check_boss_collision(player_rect, enemy, player_health, player_augment):
                    return
            else:
                if self._check_normal_enemy_collision(player_rect, enemy, player_health, player_augment):
                    return
    
    def _check_normal_enemy_collision(self, player_rect: pygame.Rect, enemy: Entity, 
                                        player_health: HealthComponent, player_augment: AugmentComponent) -> bool:
        enemy_pos = enemy.get_component(PositionComponent)
        enemy_size = enemy.get_component(SizeComponent)
        enemy_comp = enemy.get_component(EnemyComponent)
        
        if not all([enemy_pos, enemy_size]):
            return False
        
        enemy_rect = pygame.Rect(enemy_pos.x, enemy_pos.y, enemy_size.width, enemy_size.height)
        
        if player_rect.colliderect(enemy_rect):
            damage = enemy_comp.damage if enemy_comp else 1.0
            
            if player_augment:
                damage *= (1 - player_augment.damage_reduction)
                damage *= (1 - player_augment.effects.get("damage_reduction", 0.0))
            
            player_health.current_health -= damage
            player_health.invulnerable = True
            player_health.invulnerable_timer = 1000
            
            emit(EventTypes.ENEMY_COLLISION, {
                "enemy_id": enemy.id,
                "damage": damage,
                "current_health": player_health.current_health
            })
            emit(EventTypes.PLAYER_DAMAGE, {
                "amount": damage,
                "current_health": player_health.current_health
            })
            
            self.world.destroy_entity(enemy.id)
            
            if player_health.current_health <= 0:
                emit(EventTypes.PLAYER_DEATH, {})
                player = self.world.get_entity(self._player_id)
                if player:
                    player.destroy()
            
            return True
        return False
    
    def _check_boss_collision(self, player_rect: pygame.Rect, boss: Entity,
                                player_health: HealthComponent, player_augment: AugmentComponent) -> bool:
        boss_pos = boss.get_component(PositionComponent)
        boss_size = boss.get_component(SizeComponent)
        
        if not all([boss_pos, boss_size]):
            return False
        
        boss_rect = pygame.Rect(boss_pos.x, boss_pos.y, boss_size.width, boss_size.height)
        
        if player_rect.colliderect(boss_rect):
            damage = 2.0
            
            if player_augment:
                damage *= (1 - player_augment.damage_reduction)
                damage *= (1 - player_augment.effects.get("damage_reduction", 0.0))
            
            player_health.current_health -= damage
            player_health.invulnerable = True
            player_health.invulnerable_timer = 1500
            
            emit(EventTypes.PLAYER_DAMAGE, {
                "amount": damage,
                "current_health": player_health.current_health,
                "source": "boss"
            })
            
            if player_health.current_health <= 0:
                emit(EventTypes.PLAYER_DEATH, {})
                player = self.world.get_entity(self._player_id)
                if player:
                    player.destroy()
            
            return True
        return False
    
    def _check_powerup_collisions(self, current_time: int):
        from systems.powerup_system import PowerUpSystem
        
        player = self.world.get_entity(self._player_id)
        if not player or not player.active:
            return
        
        powerups = self.world.get_entities_with_tag("powerup")
        for powerup in powerups:
            if not powerup.active:
                continue
            
            powerup_pos = powerup.get_component(PositionComponent)
            powerup_size = powerup.get_component(SizeComponent)
            player_pos = player.get_component(PositionComponent)
            player_size = player.get_component(SizeComponent)
            player_augment = player.get_component(AugmentComponent)
            
            if not all([powerup_pos, powerup_size, player_pos, player_size]):
                continue
            
            size_multiplier = 1.0
            if player_augment:
                size_multiplier = player_augment.effects.get("player_size_multiplier", 1.0)
            
            actual_width = int(player_size.width * size_multiplier)
            actual_height = int(player_size.height * size_multiplier)
            
            player_rect = pygame.Rect(
                player_pos.x + (player_size.width - actual_width) // 2,
                player_pos.y + (player_size.height - actual_height) // 2,
                actual_width,
                actual_height
            )
            powerup_rect = pygame.Rect(powerup_pos.x, powerup_pos.y, powerup_size.width, powerup_size.height)
            
            if player_rect.colliderect(powerup_rect):
                powerup_comp = powerup.get_component(PowerUpComponent)
                if powerup_comp:
                    self._activate_powerup(powerup, powerup_comp, player, current_time)
                
                self.world.destroy_entity(powerup.id)
    
    def _activate_powerup(self, powerup: Entity, powerup_comp: 'PowerUpComponent', 
                           player: Entity, current_time: int):
        player_health = player.get_component(HealthComponent)
        player_augment = player.get_component(AugmentComponent)
        
        powerup_type = powerup_comp.powerup_type
        
        emit(EventTypes.POWERUP_PICKUP, {"type": powerup_type, "powerup_id": powerup.id})
        
        if powerup_type == "invincible":
            if player_health:
                duration = powerup_comp.duration
                if player_augment:
                    duration *= player_augment.effects.get("invincible_duration_multiplier", 1.0)
                player_health.invulnerable = True
                player_health.invulnerable_timer = duration
                
                emit(EventTypes.POWERUP_ACTIVATE, {
                    "type": "invincible",
                    "duration": duration
                })
        
        elif powerup_type == "slow":
            if player_augment:
                player_augment.temporary_effects = player_augment.temporary_effects if hasattr(player_augment, 'temporary_effects') else {}
                player_augment.temporary_effects["slow"] = {
                    "multiplier": 0.5,
                    "end_time": current_time + powerup_comp.duration
                }
                
                player_augment.enemy_slow_multiplier = 0.5
                
                emit(EventTypes.POWERUP_ACTIVATE, {
                    "type": "slow",
                    "duration": powerup_comp.duration
                })
        
        elif powerup_type == "score":
            if player_augment:
                player_augment.temporary_effects = player_augment.temporary_effects if hasattr(player_augment, 'temporary_effects') else {}
                player_augment.temporary_effects["score_multiplier"] = {
                    "multiplier": 2,
                    "end_time": current_time + powerup_comp.duration
                }
                
                emit(EventTypes.POWERUP_ACTIVATE, {
                    "type": "score",
                    "duration": powerup_comp.duration,
                    "multiplier": 2
                })
        
        elif powerup_type == "heal":
            if player_health:
                heal_amount = powerup_comp.heal_amount if powerup_comp.heal_amount > 0 else 25
                player_health.current_health = min(player_health.max_health, player_health.current_health + heal_amount)
                
                emit(EventTypes.PLAYER_HEAL, {
                    "amount": heal_amount,
                    "current_health": player_health.current_health
                })
                emit(EventTypes.POWERUP_ACTIVATE, {
                    "type": "heal",
                    "amount": heal_amount
                })
        
        elif powerup_type == "magnet":
            if player_augment:
                player_augment.effects["magnet_active"] = True
                player_augment.temporary_effects = player_augment.temporary_effects if hasattr(player_augment, 'temporary_effects') else {}
                player_augment.temporary_effects["magnet"] = {
                    "end_time": current_time + powerup_comp.duration
                }
                
                emit(EventTypes.POWERUP_ACTIVATE, {
                    "type": "magnet",
                    "duration": powerup_comp.duration
                })
