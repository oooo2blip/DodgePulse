import pygame
import random
import math
import config
from ecs import System, World, Entity, PositionComponent, VelocityComponent, SizeComponent, ColorComponent, HealthComponent, RenderComponent, EnemyComponent, BossComponent, AugmentComponent
from event_bus import EventTypes, emit
from config_loader import config_loader


class EnemySystem(System):
    def __init__(self, world: World):
        super().__init__(world)
        self._last_spawn_time = 0
        self._spawn_interval = config.ENEMY_SPAWN_INTERVAL
        self._player_id: str = ""
        
    def set_player_id(self, player_id: str):
        self._player_id = player_id
    
    def set_spawn_interval(self, interval: int):
        self._spawn_interval = interval
    
    def spawn_enemy(self, enemy_type: str = "straight", min_speed: float = 2, max_speed: float = 5, x_pos: float = None) -> Entity:
        enemy_config = config_loader.get_enemy_type(enemy_type)
        if not enemy_config:
            enemy_config = {
                "size_range": [20, 40],
                "speed_range": [min_speed, max_speed],
                "color": [255, 0, 0],
                "inner_color": [200, 0, 0],
                "damage": 1.0,
                "points": 10
            }
        
        size_range = enemy_config.get("size_range", [20, 40])
        size = random.randint(size_range[0], size_range[1])
        
        speed_range = enemy_config.get("speed_range", [min_speed, max_speed])
        base_speed = random.randint(int(speed_range[0]), int(speed_range[1]))
        
        if x_pos is None:
            x_pos = random.randint(0, config.SCREEN_WIDTH - size)
        
        color = tuple(enemy_config.get("color", [255, 0, 0]))
        damage = enemy_config.get("damage", 1.0)
        points = enemy_config.get("points", 10)
        
        enemy = self.world.create_entity()
        enemy.add_tag("enemy")
        
        enemy.add_component(PositionComponent(x_pos, -size))
        enemy.add_component(VelocityComponent(0, base_speed, base_speed))
        enemy.add_component(SizeComponent(size, size))
        enemy.add_component(ColorComponent(*color))
        enemy.add_component(RenderComponent(render_type="enemy", layer=5))
        enemy.add_component(EnemyComponent(enemy_type, base_speed))
        
        enemy_comp = enemy.get_component(EnemyComponent)
        if enemy_comp:
            enemy_comp.damage = damage
            enemy_comp.points = points
        
        self.world.register_entity_components(enemy)
        emit(EventTypes.ENEMY_SPAWN, {"enemy_id": enemy.id, "type": enemy_type})
        
        return enemy
    
    def spawn_boss(self, boss_type: str = "basic") -> Entity:
        boss_config = config_loader.get_boss_type(boss_type)
        if not boss_config:
            return self.spawn_enemy("straight")
        
        size = boss_config.get("size", 80)
        max_health = boss_config.get("max_health", 100.0)
        speed = boss_config.get("speed", 1.0)
        color = tuple(boss_config.get("color", [255, 0, 100]))
        phases = boss_config.get("phases", [])
        
        boss = self.world.create_entity("boss")
        boss.add_tag("boss")
        boss.add_tag("enemy")
        
        start_x = config.SCREEN_WIDTH // 2 - size // 2
        start_y = -size
        
        boss.add_component(PositionComponent(start_x, start_y))
        boss.add_component(VelocityComponent(0, speed, speed))
        boss.add_component(SizeComponent(size, size))
        boss.add_component(ColorComponent(*color))
        boss.add_component(HealthComponent(max_health, max_health))
        boss.add_component(RenderComponent(render_type="boss", layer=6))
        boss.add_component(BossComponent(boss_type, 1))
        
        boss_comp = boss.get_component(BossComponent)
        if boss_comp and phases:
            boss_comp.max_phases = len(phases)
        
        self.world.register_entity_components(boss)
        emit(EventTypes.BOSS_SPAWN, {"boss_id": boss.id, "type": boss_type})
        
        return boss
    
    def update(self, dt: float, current_time: int):
        self._update_enemies(current_time)
        self._update_bosses(dt, current_time)
        
    def _update_enemies(self, current_time: int):
        player = self.world.get_entity(self._player_id)
        player_pos = None
        if player:
            player_pos = player.get_component(PositionComponent)
        
        enemies = self.world.get_entities_with_tag("enemy")
        for enemy in enemies:
            if not enemy.active:
                continue
            
            pos = enemy.get_component(PositionComponent)
            vel = enemy.get_component(VelocityComponent)
            enemy_comp = enemy.get_component(EnemyComponent)
            
            if not all([pos, vel, enemy_comp]):
                continue
            
            if enemy_comp.enemy_type == "straight":
                self._move_straight(pos, vel)
            elif enemy_comp.enemy_type == "tracking" and player_pos:
                self._move_tracking(pos, vel, player_pos, enemy_comp)
            elif enemy_comp.enemy_type == "random":
                self._move_random(pos, vel, enemy_comp)
            elif enemy_comp.enemy_type == "fast":
                self._move_straight(pos, vel)
            elif enemy_comp.enemy_type == "big":
                self._move_straight(pos, vel)
            elif enemy_comp.enemy_type == "explosive":
                self._move_explosive(pos, vel, enemy, current_time)
            
            if pos.y > config.SCREEN_HEIGHT:
                self.world.destroy_entity(enemy.id)
                emit(EventTypes.ENEMY_DESTROY, {"enemy_id": enemy.id, "reason": "off_screen"})
    
    def _move_straight(self, pos: PositionComponent, vel: VelocityComponent):
        player = self.world.get_entity(self._player_id)
        slow_multiplier = 1.0
        if player:
            augment_comp = player.get_component(AugmentComponent)
            if augment_comp:
                slow_multiplier = augment_comp.enemy_slow_multiplier
        
        pos.y += vel.base_speed * slow_multiplier
    
    def _move_tracking(self, pos: PositionComponent, vel: VelocityComponent, player_pos: PositionComponent, enemy_comp: EnemyComponent):
        player = self.world.get_entity(self._player_id)
        slow_multiplier = 1.0
        if player:
            augment_comp = player.get_component(AugmentComponent)
            if augment_comp:
                slow_multiplier = augment_comp.enemy_slow_multiplier
        
        target_x = player_pos.x + config.PLAYER_SIZE // 2
        enemy_center_x = pos.x + vel.base_speed // 2
        
        dx = target_x - enemy_center_x
        if abs(dx) > 2:
            tracking_speed = min(3, vel.base_speed)
            if dx > 0:
                pos.x += tracking_speed * slow_multiplier
            else:
                pos.x -= tracking_speed * slow_multiplier
        
        pos.y += vel.base_speed * slow_multiplier
        
        pos.x = max(0, min(config.SCREEN_WIDTH - 20, pos.x))
    
    def _move_random(self, pos: PositionComponent, vel: VelocityComponent, enemy_comp: EnemyComponent):
        player = self.world.get_entity(self._player_id)
        slow_multiplier = 1.0
        if player:
            augment_comp = player.get_component(AugmentComponent)
            if augment_comp:
                slow_multiplier = augment_comp.enemy_slow_multiplier
        
        enemy_comp.random_timer += 1
        if enemy_comp.random_timer >= 60:
            enemy_comp.random_timer = 0
            angle = random.uniform(math.pi / 4, 3 * math.pi / 4)
            vel.vx = math.cos(angle) * vel.base_speed
            vel.vy = abs(math.sin(angle) * vel.base_speed)
        
        pos.x += vel.vx * slow_multiplier
        pos.y += vel.vy * slow_multiplier
        
        if pos.x < 0 or pos.x > config.SCREEN_WIDTH - 20:
            vel.vx = -vel.vx
            pos.x = max(0, min(config.SCREEN_WIDTH - 20, pos.x))
    
    def _move_explosive(self, pos: PositionComponent, vel: VelocityComponent, enemy: Entity, current_time: int):
        player = self.world.get_entity(self._player_id)
        slow_multiplier = 1.0
        if player:
            augment_comp = player.get_component(AugmentComponent)
            if augment_comp:
                slow_multiplier = augment_comp.enemy_slow_multiplier
        
        pos.y += vel.base_speed * slow_multiplier
        
        if pos.y >= config.SCREEN_HEIGHT - 50:
            enemy_comp = enemy.get_component(EnemyComponent)
            size_comp = enemy.get_component(SizeComponent)
            
            if enemy_comp and size_comp:
                split_count = 3
                for i in range(split_count):
                    angle = (i - split_count // 2) * 0.3
                    new_x = pos.x + size_comp.width // 2 + math.sin(angle) * 50
                    self.spawn_enemy("fast", 4, 6, new_x)
            
            self.world.destroy_entity(enemy.id)
    
    def _update_bosses(self, dt: float, current_time: int):
        bosses = self.world.get_entities_with_tag("boss")
        for boss in bosses:
            if not boss.active:
                continue
            
            pos = boss.get_component(PositionComponent)
            vel = boss.get_component(VelocityComponent)
            size_comp = boss.get_component(SizeComponent)
            health_comp = boss.get_component(HealthComponent)
            boss_comp = boss.get_component(BossComponent)
            
            if not all([pos, vel, size_comp, health_comp, boss_comp]):
                continue
            
            if pos.y < 50:
                pos.y += vel.base_speed
            else:
                self._update_boss_movement(boss, pos, size_comp, boss_comp, dt)
            
            self._update_boss_attack(boss, boss_comp, current_time)
            self._update_boss_phase(boss, health_comp, boss_comp)
            
            if health_comp.current_health <= 0:
                boss_config = config_loader.get_boss_type(boss_comp.boss_type)
                rewards = boss_config.get("rewards", {}) if boss_config else {}
                emit(EventTypes.BOSS_DEFEAT, {
                    "boss_id": boss.id,
                    "type": boss_comp.boss_type,
                    "score": rewards.get("score", 500)
                })
                self.world.destroy_entity(boss.id)
    
    def _update_boss_movement(self, boss: Entity, pos: PositionComponent, size: SizeComponent, boss_comp: BossComponent, dt: float):
        boss_config = config_loader.get_boss_type(boss_comp.boss_type)
        if not boss_config:
            return
        
        phases = boss_config.get("phases", [])
        if boss_comp.phase <= len(phases):
            phase_data = phases[boss_comp.phase - 1]
            movement = phase_data.get("movement", "horizontal")
            
            if movement == "horizontal":
                if not hasattr(boss, "move_direction"):
                    boss.move_direction = 1
                pos.x += 2 * boss.move_direction
                if pos.x <= 0 or pos.x >= config.SCREEN_WIDTH - size.width:
                    boss.move_direction *= -1
            
            elif movement == "circular":
                if not hasattr(boss, "circle_angle"):
                    boss.circle_angle = 0
                boss.circle_angle += 0.02
                center_x = config.SCREEN_WIDTH // 2 - size.width // 2
                radius = 150
                pos.x = center_x + math.cos(boss.circle_angle) * radius
                pos.y = 50 + math.sin(boss.circle_angle) * 50
            
            elif movement == "teleport":
                if not hasattr(boss, "teleport_timer"):
                    boss.teleport_timer = 0
                boss.teleport_timer += dt
                if boss.teleport_timer >= 3000:
                    boss.teleport_timer = 0
                    pos.x = random.randint(50, config.SCREEN_WIDTH - size.width - 50)
            
            elif movement == "chaos":
                if random.random() < 0.01:
                    pos.x = random.randint(50, config.SCREEN_WIDTH - size.width - 50)
                pos.x += random.uniform(-3, 3)
                pos.x = max(0, min(config.SCREEN_WIDTH - size.width, pos.x))
    
    def _update_boss_attack(self, boss: Entity, boss_comp: BossComponent, current_time: int):
        boss_config = config_loader.get_boss_type(boss_comp.boss_type)
        if not boss_config:
            return
        
        phases = boss_config.get("phases", [])
        if boss_comp.phase > len(phases):
            return
        
        phase_data = phases[boss_comp.phase - 1]
        attack_pattern = phase_data.get("attack_pattern", "straight_barrage")
        spawn_interval = phase_data.get("spawn_interval", 2000)
        minion_types = phase_data.get("minion_types", ["straight"])
        
        boss_comp.attack_timer += 16
        if boss_comp.attack_timer >= spawn_interval:
            boss_comp.attack_timer = 0
            
            attack_config = config_loader.get_attack_pattern(attack_pattern)
            if attack_config:
                enemy_count = attack_config.get("enemy_count", 5)
                for i in range(enemy_count):
                    if minion_types:
                        enemy_type = random.choice(minion_types)
                        pos = boss.get_component(PositionComponent)
                        size = boss.get_component(SizeComponent)
                        if pos and size:
                            x_pos = pos.x + size.width // 2 + random.uniform(-100, 100)
                            self.spawn_enemy(enemy_type, 3, 6, x_pos)
            
            emit(EventTypes.ENEMY_SPAWN, {"is_boss_attack": True, "pattern": attack_pattern})
    
    def _update_boss_phase(self, boss: Entity, health: HealthComponent, boss_comp: BossComponent):
        boss_config = config_loader.get_boss_type(boss_comp.boss_type)
        if not boss_config:
            return
        
        phases = boss_config.get("phases", [])
        health_pct = health.current_health / health.max_health
        
        for i, phase in enumerate(reversed(phases), 1):
            phase_num = len(phases) - i + 1
            threshold = phase.get("health_threshold", 1.0)
            
            if health_pct <= threshold and phase_num > boss_comp.phase:
                boss_comp.phase = phase_num
                emit(EventTypes.BOSS_PHASE_CHANGE, {
                    "boss_id": boss.id,
                    "old_phase": boss_comp.phase - 1,
                    "new_phase": boss_comp.phase
                })
                break
