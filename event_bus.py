from typing import Dict, List, Callable, Any, Optional
from collections import defaultdict
import uuid


class Event:
    def __init__(self, event_type: str, data: Optional[Dict] = None):
        self.id = str(uuid.uuid4())[:8]
        self.event_type = event_type
        self.data = data if data else {}
        self.propagate = True
        self.timestamp = 0

    def stop_propagation(self):
        self.propagate = False

    def __repr__(self):
        return f"Event(type={self.event_type}, data={self.data})"


class EventTypes:
    GAME_START = "game_start"
    GAME_PAUSE = "game_pause"
    GAME_RESUME = "game_resume"
    GAME_OVER = "game_over"
    
    LEVEL_UP = "level_up"
    SCORE_CHANGE = "score_change"
    
    PLAYER_DAMAGE = "player_damage"
    PLAYER_HEAL = "player_heal"
    PLAYER_DEATH = "player_death"
    PLAYER_SKILL_USE = "player_skill_use"
    PLAYER_SKILL_COOLDOWN_START = "player_skill_cooldown_start"
    PLAYER_SKILL_COOLDOWN_END = "player_skill_cooldown_end"
    
    ENEMY_SPAWN = "enemy_spawn"
    ENEMY_DESTROY = "enemy_destroy"
    ENEMY_COLLISION = "enemy_collision"
    
    POWERUP_SPAWN = "powerup_spawn"
    POWERUP_PICKUP = "powerup_pickup"
    POWERUP_ACTIVATE = "powerup_activate"
    POWERUP_EXPIRE = "powerup_expire"
    
    AUGMENT_SELECT = "augment_select"
    AUGMENT_SHOW_OPTIONS = "augment_show_options"
    AUGMENT_ACTIVATE = "augment_activate"
    
    WAVE_START = "wave_start"
    WAVE_COMPLETE = "wave_complete"
    
    BOSS_SPAWN = "boss_spawn"
    BOSS_PHASE_CHANGE = "boss_phase_change"
    BOSS_DEFEAT = "boss_defeat"
    
    UI_NOTIFICATION = "ui_notification"
    UI_UPDATE = "ui_update"
    
    CONFIG_LOADED = "config_loaded"


class EventBus:
    _instance: Optional['EventBus'] = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._initialize()
        return cls._instance
    
    def _initialize(self):
        self._listeners: Dict[str, List[Dict]] = defaultdict(list)
        self._global_listeners: List[Callable] = []
        self._event_queue: List[Event] = []
        self._processing = False

    def subscribe(self, event_type: str, callback: Callable[[Event], None], priority: int = 0) -> str:
        listener_id = str(uuid.uuid4())[:8]
        listener = {
            "id": listener_id,
            "callback": callback,
            "priority": priority
        }
        self._listeners[event_type].append(listener)
        self._listeners[event_type].sort(key=lambda x: x["priority"], reverse=True)
        return listener_id

    def subscribe_all(self, callback: Callable[[Event], None]) -> str:
        listener_id = str(uuid.uuid4())[:8]
        self._global_listeners.append({
            "id": listener_id,
            "callback": callback
        })
        return listener_id

    def unsubscribe(self, event_type: str, listener_id: str):
        if event_type in self._listeners:
            self._listeners[event_type] = [
                l for l in self._listeners[event_type] 
                if l["id"] != listener_id
            ]

    def unsubscribe_all(self, listener_id: str):
        self._global_listeners = [
            l for l in self._global_listeners 
            if l["id"] != listener_id
        ]

    def emit(self, event_type: str, data: Optional[Dict] = None, immediate: bool = False) -> Event:
        event = Event(event_type, data)
        if immediate:
            self._process_event(event)
        else:
            self._event_queue.append(event)
        return event

    def emit_event(self, event: Event, immediate: bool = False):
        if immediate:
            self._process_event(event)
        else:
            self._event_queue.append(event)

    def _process_event(self, event: Event):
        for listener in self._global_listeners:
            if event.propagate:
                try:
                    listener["callback"](event)
                except Exception as e:
                    print(f"Error in global listener: {e}")
        
        if event.event_type in self._listeners:
            for listener in self._listeners[event.event_type]:
                if not event.propagate:
                    break
                try:
                    listener["callback"](event)
                except Exception as e:
                    print(f"Error in listener for {event.event_type}: {e}")

    def process(self):
        self._processing = True
        while self._event_queue:
            event = self._event_queue.pop(0)
            self._process_event(event)
        self._processing = False

    def clear(self):
        self._event_queue.clear()

    def get_queue_size(self) -> int:
        return len(self._event_queue)


event_bus = EventBus()


def subscribe(event_type: str, priority: int = 0):
    def decorator(func: Callable[[Event], None]):
        event_bus.subscribe(event_type, func, priority)
        return func
    return decorator


def subscribe_all():
    def decorator(func: Callable[[Event], None]):
        event_bus.subscribe_all(func)
        return func
    return decorator


def emit(event_type: str, data: Optional[Dict] = None, immediate: bool = False):
    return event_bus.emit(event_type, data, immediate)
