import json
import os
from typing import Dict, Any, Optional, List
from event_bus import EventTypes, emit


class ConfigLoader:
    _instance: Optional['ConfigLoader'] = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._initialize()
        return cls._instance
    
    def _initialize(self):
        self._configs: Dict[str, Any] = {}
        self._config_dir = os.path.join(os.path.dirname(__file__), "configs")
        
    def _load_json(self, filename: str) -> Dict:
        filepath = os.path.join(self._config_dir, filename)
        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                return json.load(f)
        except (json.JSONDecodeError, IOError, FileNotFoundError) as e:
            print(f"Error loading config {filename}: {e}")
            return {}
    
    def load_all(self):
        self._configs["enemies"] = self._load_json("enemies.json")
        self._configs["powerups"] = self._load_json("powerups.json")
        self._configs["augments"] = self._load_json("augments.json")
        self._configs["levels"] = self._load_json("levels.json")
        self._configs["bosses"] = self._load_json("bosses.json")
        emit(EventTypes.CONFIG_LOADED, {"configs": list(self._configs.keys())})
        
    def get_config(self, config_type: str) -> Optional[Dict]:
        return self._configs.get(config_type)
    
    def get_enemy_type(self, enemy_type: str) -> Optional[Dict]:
        enemies = self._configs.get("enemies", {})
        return enemies.get("enemy_types", {}).get(enemy_type)
    
    def get_powerup_type(self, powerup_type: str) -> Optional[Dict]:
        powerups = self._configs.get("powerups", {})
        return powerups.get("powerup_types", {}).get(powerup_type)
    
    def get_augment_type(self, augment_id: str) -> Optional[Dict]:
        augments = self._configs.get("augments", {})
        return augments.get("augment_types", {}).get(augment_id)
    
    def get_level_data(self, level: int) -> Optional[Dict]:
        levels = self._configs.get("levels", {})
        level_list = levels.get("levels", [])
        if 1 <= level <= len(level_list):
            return level_list[level - 1]
        if level_list:
            return level_list[-1]
        return None
    
    def get_boss_type(self, boss_type: str) -> Optional[Dict]:
        bosses = self._configs.get("bosses", {})
        return bosses.get("boss_types", {}).get(boss_type)
    
    def get_augment_category(self, category: str) -> Optional[Dict]:
        augments = self._configs.get("augments", {})
        return augments.get("augment_categories", {}).get(category)
    
    def get_all_augments(self) -> List[Dict]:
        augments = self._configs.get("augments", {})
        augment_types = augments.get("augment_types", {})
        return list(augment_types.values())
    
    def get_augments_by_tier(self, tier: int) -> List[Dict]:
        all_augments = self.get_all_augments()
        return [a for a in all_augments if a.get("tier") == tier]
    
    def get_augments_by_category(self, category: str) -> List[Dict]:
        all_augments = self.get_all_augments()
        return [a for a in all_augments if a.get("category") == category]
    
    def get_global_setting(self, key: str, default: Any = None) -> Any:
        levels = self._configs.get("levels", {})
        return levels.get("global_settings", {}).get(key, default)
    
    def get_augment_selection_settings(self) -> Dict:
        augments = self._configs.get("augments", {})
        return augments.get("selection_settings", {
            "interval": 15000,
            "options_count": 3,
            "tier_1_chance": 0.5,
            "tier_2_chance": 0.35,
            "tier_3_chance": 0.15
        })
    
    def get_spawn_pattern(self, pattern_name: str) -> Optional[Dict]:
        enemies = self._configs.get("enemies", {})
        return enemies.get("spawn_patterns", {}).get(pattern_name)
    
    def get_attack_pattern(self, pattern_name: str) -> Optional[Dict]:
        bosses = self._configs.get("bosses", {})
        return bosses.get("attack_patterns", {}).get(pattern_name)


config_loader = ConfigLoader()


def load_configs():
    config_loader.load_all()
    return config_loader


def get_config_loader():
    return config_loader
