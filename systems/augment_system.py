import random
import pygame
import config
from typing import List, Dict, Optional
from ecs import System, World, Entity, AugmentComponent
from event_bus import EventTypes, emit
from config_loader import config_loader


class AugmentSystem(System):
    def __init__(self, world: World):
        super().__init__(world)
        self._player_id: str = ""
        self._last_augment_time = 0
        self._available_options: List[Dict] = []
        self._is_selecting = False
        self._player_augments: List[Dict] = []
        
    def set_player_id(self, player_id: str):
        self._player_id = player_id
    
    def is_selecting(self) -> bool:
        return self._is_selecting
    
    def get_available_options(self) -> List[Dict]:
        return self._available_options
    
    def get_player_augments(self) -> List[Dict]:
        return self._player_augments
    
    def update(self, dt: float, current_time: int):
        player = self.world.get_entity(self._player_id)
        if not player or not player.active:
            return
        
        augment_comp = player.get_component(AugmentComponent)
        if not augment_comp:
            return
        
        self._update_temporary_effects(augment_comp, current_time)
        self._update_auto_heal(player, augment_comp, dt)
        
        if not self._is_selecting:
            self._check_augment_drop(current_time)
    
    def _update_temporary_effects(self, augment_comp: AugmentComponent, current_time: int):
        if not hasattr(augment_comp, 'temporary_effects'):
            augment_comp.temporary_effects = {}
        
        for effect_type, effect_data in list(augment_comp.temporary_effects.items()):
            if current_time > effect_data.get("end_time", 0):
                del augment_comp.temporary_effects[effect_type]
                emit(EventTypes.POWERUP_EXPIRE, {"type": effect_type})
                
                if effect_type == "slow":
                    augment_comp.enemy_slow_multiplier = 1.0
                elif effect_type == "magnet":
                    augment_comp.effects["magnet_active"] = False
    
    def _update_auto_heal(self, player: Entity, augment_comp: AugmentComponent, dt: float):
        health_comp = player.get_component(AugmentComponent)
        from ecs import HealthComponent
        health_comp = player.get_component(HealthComponent)
        if not health_comp:
            return
        
        total_heal_rate = augment_comp.auto_heal_rate
        total_heal_rate += augment_comp.effects.get("auto_heal_rate", 0.0)
        
        if total_heal_rate > 0:
            health_comp.auto_heal_timer += dt
            if health_comp.auto_heal_timer >= 5000:
                health_comp.auto_heal_timer = 0
                heal_amount = health_comp.max_health * total_heal_rate
                if health_comp.current_health < health_comp.max_health:
                    health_comp.current_health = min(health_comp.max_health, health_comp.current_health + heal_amount)
                    emit(EventTypes.PLAYER_HEAL, {
                        "amount": heal_amount,
                        "current_health": health_comp.current_health
                    })
    
    def _check_augment_drop(self, current_time: int):
        settings = config_loader.get_augment_selection_settings()
        interval = settings.get("interval", 15000)
        
        if current_time - self._last_augment_time > interval:
            self._generate_augment_options()
            self._last_augment_time = current_time
    
    def _generate_augment_options(self) -> List[Dict]:
        settings = config_loader.get_augment_selection_settings()
        options_count = settings.get("options_count", 3)
        tier_1_chance = settings.get("tier_1_chance", 0.5)
        tier_2_chance = settings.get("tier_2_chance", 0.35)
        tier_3_chance = settings.get("tier_3_chance", 0.15)
        
        all_augments = config_loader.get_all_augments()
        
        player_augment_ids = [a.get("id") for a in self._player_augments]
        
        tier_1_augments = [a for a in all_augments if a.get("tier") == 1 and self._can_select_augment(a, player_augment_ids)]
        tier_2_augments = [a for a in all_augments if a.get("tier") == 2 and self._can_select_augment(a, player_augment_ids)]
        tier_3_augments = [a for a in all_augments if a.get("tier") == 3 and self._can_select_augment(a, player_augment_ids)]
        
        options = []
        
        for _ in range(options_count):
            r = random.random()
            selected_pool = []
            
            if r < tier_3_chance and tier_3_augments:
                selected_pool = tier_3_augments
            elif r < tier_3_chance + tier_2_chance and tier_2_augments:
                selected_pool = tier_2_augments
            elif tier_1_augments:
                selected_pool = tier_1_augments
            elif tier_2_augments:
                selected_pool = tier_2_augments
            elif tier_3_augments:
                selected_pool = tier_3_augments
            else:
                continue
            
            if selected_pool:
                augment = random.choice(selected_pool)
                if augment not in options:
                    options.append(augment)
                    if augment in tier_1_augments:
                        tier_1_augments.remove(augment)
                    if augment in tier_2_augments:
                        tier_2_augments.remove(augment)
                    if augment in tier_3_augments:
                        tier_3_augments.remove(augment)
        
        self._available_options = options
        self._is_selecting = True
        
        emit(EventTypes.AUGMENT_SHOW_OPTIONS, {"options": options})
        
        return options
    
    def _can_select_augment(self, augment: Dict, player_augment_ids: List[str]) -> bool:
        augment_id = augment.get("id")
        
        if augment_id in player_augment_ids:
            current_count = player_augment_ids.count(augment_id)
            max_stacks = augment.get("max_stacks", 1)
            if current_count >= max_stacks:
                return False
        
        requires = augment.get("requires", [])
        for req in requires:
            if req not in player_augment_ids:
                return False
        
        return True
    
    def select_augment(self, augment_index: int) -> bool:
        if not self._is_selecting or augment_index >= len(self._available_options):
            return False
        
        augment = self._available_options[augment_index]
        augment_id = augment.get("id")
        
        player = self.world.get_entity(self._player_id)
        if not player:
            return False
        
        augment_comp = player.get_component(AugmentComponent)
        if not augment_comp:
            return False
        
        self._apply_augment_effects(augment, augment_comp)
        
        self._player_augments.append({
            "id": augment_id,
            "name": augment.get("name"),
            "description": augment.get("description"),
            "category": augment.get("category"),
            "tier": augment.get("tier"),
            "icon": augment.get("icon")
        })
        
        augment_comp.augments = self._player_augments.copy()
        
        emit(EventTypes.AUGMENT_SELECT, {"augment": augment, "augments": self._player_augments})
        emit(EventTypes.AUGMENT_ACTIVATE, {"augment_id": augment_id, "effects": augment.get("effects", {})})
        
        self._is_selecting = False
        self._available_options = []
        
        return True
    
    def _apply_augment_effects(self, augment: Dict, augment_comp: AugmentComponent):
        effects = augment.get("effects", {})
        
        if "move_speed_bonus" in effects:
            augment_comp.move_speed_bonus += effects["move_speed_bonus"]
        
        if "score_multiplier_bonus" in effects:
            augment_comp.score_multiplier_bonus *= effects["score_multiplier_bonus"]
        
        if "enemy_slow_multiplier" in effects:
            augment_comp.enemy_slow_multiplier *= effects["enemy_slow_multiplier"]
        
        if "damage_reduction" in effects:
            augment_comp.damage_reduction += effects["damage_reduction"]
        
        if "auto_heal_rate" in effects:
            augment_comp.auto_heal_rate += effects["auto_heal_rate"]
        
        if not hasattr(augment_comp, 'effects'):
            augment_comp.effects = {}
        
        for key, value in effects.items():
            if key not in augment_comp.effects:
                augment_comp.effects[key] = value
            elif isinstance(value, (int, float)):
                if key in ["move_speed_bonus", "damage_reduction", "auto_heal_rate"]:
                    augment_comp.effects[key] += value
                elif key in ["score_multiplier_bonus", "enemy_slow_multiplier"]:
                    augment_comp.effects[key] *= value
            else:
                augment_comp.effects[key] = value
    
    def get_score_multiplier(self) -> float:
        base_multiplier = 1.0
        
        player = self.world.get_entity(self._player_id)
        if not player:
            return base_multiplier
        
        augment_comp = player.get_component(AugmentComponent)
        if not augment_comp:
            return base_multiplier
        
        base_multiplier *= augment_comp.score_multiplier_bonus
        
        if hasattr(augment_comp, 'temporary_effects'):
            score_effect = augment_comp.temporary_effects.get("score_multiplier", {})
            if score_effect:
                base_multiplier *= score_effect.get("multiplier", 1.0)
        
        critical_chance = augment_comp.effects.get("critical_chance", 0.0)
        if random.random() < critical_chance:
            base_multiplier *= 2
        
        return base_multiplier
    
    def get_enemy_slow_multiplier(self) -> float:
        player = self.world.get_entity(self._player_id)
        if not player:
            return 1.0
        
        augment_comp = player.get_component(AugmentComponent)
        if not augment_comp:
            return 1.0
        
        return augment_comp.enemy_slow_multiplier
    
    def reset(self):
        self._player_augments = []
        self._available_options = []
        self._is_selecting = False
        self._last_augment_time = 0
