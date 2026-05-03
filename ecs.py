import uuid
from typing import Dict, List, Any, Set, Type, Callable, Optional
from collections import defaultdict


class Entity:
    def __init__(self, entity_id: Optional[str] = None):
        self.id = entity_id if entity_id else str(uuid.uuid4())[:8]
        self._components: Dict[str, Any] = {}
        self._tags: Set[str] = set()
        self.active = True

    def add_component(self, component: Any) -> 'Entity':
        component_name = component.__class__.__name__
        self._components[component_name] = component
        return self

    def remove_component(self, component_type: Type) -> 'Entity':
        component_name = component_type.__name__
        if component_name in self._components:
            del self._components[component_name]
        return self

    def get_component(self, component_type: Type) -> Optional[Any]:
        component_name = component_type.__name__
        return self._components.get(component_name)

    def has_component(self, component_type: Type) -> bool:
        return component_type.__name__ in self._components

    def add_tag(self, tag: str) -> 'Entity':
        self._tags.add(tag)
        return self

    def remove_tag(self, tag: str) -> 'Entity':
        self._tags.discard(tag)
        return self

    def has_tag(self, tag: str) -> bool:
        return tag in self._tags

    def get_tags(self) -> Set[str]:
        return self._tags.copy()

    def destroy(self) -> 'Entity':
        self.active = False
        self._components.clear()
        self._tags.clear()
        return self


class Component:
    pass


class PositionComponent(Component):
    def __init__(self, x: float = 0.0, y: float = 0.0):
        self.x = x
        self.y = y


class VelocityComponent(Component):
    def __init__(self, vx: float = 0.0, vy: float = 0.0, speed: float = 0.0):
        self.vx = vx
        self.vy = vy
        self.base_speed = speed
        self.speed_multiplier = 1.0


class SizeComponent(Component):
    def __init__(self, width: float = 0.0, height: float = 0.0):
        self.width = width
        self.height = height
        self.scale = 1.0


class ColorComponent(Component):
    def __init__(self, r: int = 255, g: int = 255, b: int = 255):
        self.color = (r, g, b)
        self.original_color = (r, g, b)
        self.alpha = 255


class HealthComponent(Component):
    def __init__(self, max_health: float = 100.0, current_health: Optional[float] = None):
        self.max_health = max_health
        self.current_health = current_health if current_health is not None else max_health
        self.invulnerable = False
        self.invulnerable_timer = 0.0
        self.damage_reduction = 0.0
        self.auto_heal_rate = 0.0
        self.auto_heal_timer = 0.0


class InputComponent(Component):
    def __init__(self):
        self.keys = {}
        self.key_pressed: Dict[int, bool] = {}
        self.key_just_pressed: Dict[int, bool] = {}


class RenderComponent(Component):
    def __init__(self, render_type: str = "rect", layer: int = 0):
        self.render_type = render_type
        self.layer = layer
        self.visible = True
        self.animation_scale = 1.0
        self.animation_direction = 1.0
        self.pulse_speed = 0.02


class EnemyComponent(Component):
    def __init__(self, enemy_type: str = "straight", base_speed: float = 3.0):
        self.enemy_type = enemy_type
        self.base_speed = base_speed
        self.random_timer = 0
        self.target_x = 0.0
        self.points = 10
        self.damage = 1.0


class PowerUpComponent(Component):
    def __init__(self, powerup_type: str = "invincible", duration: float = 5000.0):
        self.powerup_type = powerup_type
        self.duration = duration
        self.animation_angle = 0.0


class AugmentComponent(Component):
    def __init__(self):
        self.augments: List[Dict] = []
        self.move_speed_bonus = 0.0
        self.score_multiplier_bonus = 1.0
        self.enemy_slow_multiplier = 1.0
        self.damage_reduction = 0.0
        self.auto_heal_rate = 0.0
        self.effects: Dict[str, Any] = {}
        self.temporary_effects: Dict[str, Dict] = {}


class SkillComponent(Component):
    def __init__(self):
        self.skills: Dict[str, Dict] = {
            "dash": {
                "cooldown": 3000.0,
                "current_cooldown": 0.0,
                "duration": 200.0,
                "remaining_duration": 0.0,
                "active": False,
                "speed_multiplier": 3.0
            },
            "shield": {
                "cooldown": 8000.0,
                "current_cooldown": 0.0,
                "duration": 2000.0,
                "remaining_duration": 0.0,
                "active": False
            }
        }


class BossComponent(Component):
    def __init__(self, boss_type: str = "basic", phase: int = 1):
        self.boss_type = boss_type
        self.phase = phase
        self.max_phases = 3
        self.attack_pattern = 0
        self.attack_timer = 0.0
        self.spawn_minion_timer = 0.0


class WaveComponent(Component):
    def __init__(self):
        self.wave_number = 1
        self.wave_timer = 0.0
        self.enemies_spawned = 0
        self.enemies_to_spawn = 5
        self.spawn_delay = 1000.0
        self.boss_wave = False


class System:
    def __init__(self, world: 'World'):
        self.world = world

    def update(self, dt: float, current_time: int):
        pass

    def render(self):
        pass


class World:
    def __init__(self):
        self._entities: Dict[str, Entity] = {}
        self._systems: List[System] = []
        self._component_entities: Dict[str, Set[str]] = defaultdict(set)
        self._tag_entities: Dict[str, Set[str]] = defaultdict(set)
        self._entities_to_remove: Set[str] = set()

    def create_entity(self, entity_id: Optional[str] = None) -> Entity:
        entity = Entity(entity_id)
        self._entities[entity.id] = entity
        return entity

    def get_entity(self, entity_id: str) -> Optional[Entity]:
        return self._entities.get(entity_id)

    def destroy_entity(self, entity_id: str):
        if entity_id in self._entities:
            entity = self._entities[entity_id]
            entity.active = False
            self._entities_to_remove.add(entity_id)
            for component_name in list(entity._components.keys()):
                if component_name in self._component_entities:
                    self._component_entities[component_name].discard(entity_id)
            for tag in list(entity._tags):
                if tag in self._tag_entities:
                    self._tag_entities[tag].discard(entity_id)

    def _cleanup_entities(self):
        for entity_id in self._entities_to_remove:
            if entity_id in self._entities:
                del self._entities[entity_id]
        self._entities_to_remove.clear()

    def register_entity_components(self, entity: Entity):
        for component_name in entity._components.keys():
            self._component_entities[component_name].add(entity.id)
        for tag in entity._tags:
            self._tag_entities[tag].add(entity.id)

    def add_system(self, system: System) -> System:
        self._systems.append(system)
        return system

    def get_entities_with_components(self, *component_types: Type) -> List[Entity]:
        if not component_types:
            return []
        
        component_names = [ct.__name__ for ct in component_types]
        entity_ids: Optional[Set[str]] = None
        
        for name in component_names:
            if name not in self._component_entities:
                return []
            if entity_ids is None:
                entity_ids = self._component_entities[name].copy()
            else:
                entity_ids.intersection_update(self._component_entities[name])
        
        if entity_ids is None:
            return []
        
        return [self._entities[eid] for eid in entity_ids 
                if eid in self._entities and self._entities[eid].active]

    def get_entities_with_tag(self, tag: str) -> List[Entity]:
        if tag not in self._tag_entities:
            return []
        return [self._entities[eid] for eid in self._tag_entities[tag] 
                if eid in self._entities and self._entities[eid].active]

    def update(self, dt: float, current_time: int):
        for system in self._systems:
            system.update(dt, current_time)
        self._cleanup_entities()

    def render(self):
        for system in self._systems:
            system.render()
