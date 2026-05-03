import pygame
import random
import config
from ecs import System, World, Entity, WaveComponent
from event_bus import EventTypes, emit
from config_loader import config_loader


class WaveSystem(System):
    def __init__(self, world: World):
        super().__init__(world)
        self._current_level = 1
        self._wave_number = 1
        self._wave_timer = 0.0
        self._enemies_spawned = 0
        self._enemies_to_spawn = 5
        self._spawn_delay = 1000.0
        self._last_spawn_time = 0
        self._boss_wave = False
        self._player_id: str = ""
        self._level_data = None
        
    def set_player_id(self, player_id: str):
        self._player_id = player_id
    
    def set_level(self, level: int):
        self._current_level = level
        self._wave_number = 1
        self._load_level_data()
    
    def _load_level_data(self):
        self._level_data = config_loader.get_level_data(self._current_level)
        if self._level_data:
            self._enemies_to_spawn = self._level_data.get("waves", 5) * 2
            self._boss_wave = self._level_data.get("boss_wave", False)
    
    def update(self, dt: float, current_time: int):
        if self._level_data is None:
            self._load_level_data()
        
        self._wave_timer += dt
        
        from systems.enemy_system import EnemySystem
        enemy_system = None
        for system in self.world._systems:
            if isinstance(system, EnemySystem):
                enemy_system = system
                break
        
        if enemy_system is None:
            return
        
        enemies = self.world.get_entities_with_tag("enemy")
        active_enemies = [e for e in enemies if e.active and not e.has_tag("boss")]
        
        if len(active_enemies) == 0 and self._enemies_spawned >= self._enemies_to_spawn:
            self._next_wave(current_time)
        
        if self._enemies_spawned < self._enemies_to_spawn:
            if current_time - self._last_spawn_time > self._spawn_delay:
                self._spawn_wave_enemy(enemy_system)
                self._last_spawn_time = current_time
    
    def _spawn_wave_enemy(self, enemy_system: 'EnemySystem'):
        if self._level_data is None:
            return
        
        enemy_types_data = self._level_data.get("enemy_types", {"straight": 1.0})
        
        total_weight = sum(enemy_types_data.values())
        r = random.uniform(0, total_weight)
        cumulative = 0
        selected_type = "straight"
        
        for enemy_type, weight in enemy_types_data.items():
            cumulative += weight
            if r <= cumulative:
                selected_type = enemy_type
                break
        
        min_speed = self._level_data.get("enemy_min_speed", 2)
        max_speed = self._level_data.get("enemy_max_speed", 5)
        
        enemy_system.spawn_enemy(selected_type, min_speed, max_speed)
        self._enemies_spawned += 1
    
    def _next_wave(self, current_time: int):
        max_waves = self._level_data.get("waves", 5) if self._level_data else 5
        
        if self._wave_number < max_waves:
            self._wave_number += 1
            self._enemies_spawned = 0
            self._enemies_to_spawn = 5 + self._wave_number * 2
            
            spawn_interval = self._level_data.get("enemy_spawn_interval", 1000) if self._level_data else 1000
            self._spawn_delay = max(200, spawn_interval * (1 - self._wave_number * 0.05))
            
            emit(EventTypes.WAVE_START, {
                "level": self._current_level,
                "wave": self._wave_number,
                "total_waves": max_waves,
                "enemies_to_spawn": self._enemies_to_spawn
            })
        
        else:
            if self._boss_wave and not self._is_boss_active():
                self._spawn_boss()
            else:
                emit(EventTypes.WAVE_COMPLETE, {
                    "level": self._current_level,
                    "waves_completed": self._wave_number
                })
    
    def _is_boss_active(self) -> bool:
        bosses = self.world.get_entities_with_tag("boss")
        return any(b.active for b in bosses)
    
    def _spawn_boss(self):
        boss_type = self._level_data.get("boss_type", "basic") if self._level_data else "basic"
        
        from systems.enemy_system import EnemySystem
        enemy_system = None
        for system in self.world._systems:
            if isinstance(system, EnemySystem):
                enemy_system = system
                break
        
        if enemy_system:
            enemy_system.spawn_boss(boss_type)
    
    def get_current_wave(self) -> int:
        return self._wave_number
    
    def get_total_waves(self) -> int:
        if self._level_data:
            return self._level_data.get("waves", 5)
        return 5
    
    def is_boss_wave(self) -> bool:
        return self._boss_wave
    
    def get_enemies_remaining(self) -> int:
        enemies = self.world.get_entities_with_tag("enemy")
        active_enemies = [e for e in enemies if e.active]
        return len(active_enemies) + (self._enemies_to_spawn - self._enemies_spawned)
    
    def reset(self):
        self._wave_number = 1
        self._wave_timer = 0.0
        self._enemies_spawned = 0
        self._enemies_to_spawn = 5
        self._last_spawn_time = 0
        self._load_level_data()
