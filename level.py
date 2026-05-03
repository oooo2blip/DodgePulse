import config


class LevelManager:
    def __init__(self):
        self.current_level = 1
        self.max_level = len(config.LEVEL_DATA)
        self.use_time_threshold = True
        self.level_up_callback = None

    def reset(self):
        self.current_level = 1

    def get_current_level_data(self):
        if 0 <= self.current_level - 1 < len(config.LEVEL_DATA):
            return config.LEVEL_DATA[self.current_level - 1]
        return config.LEVEL_DATA[-1]

    def check_level_up(self, elapsed_time, score):
        previous_level = self.current_level

        if self.use_time_threshold:
            thresholds = config.LEVEL_THRESHOLD_TIME
        else:
            thresholds = config.LEVEL_THRESHOLD_SCORE

        for i, threshold in enumerate(reversed(thresholds)):
            if self.use_time_threshold:
                if elapsed_time >= threshold:
                    new_level = len(thresholds) - i
                    break
            else:
                if score >= threshold:
                    new_level = len(thresholds) - i
                    break
        else:
            new_level = 1

        if new_level > self.max_level:
            new_level = self.max_level

        self.current_level = new_level

        if self.current_level > previous_level and self.level_up_callback:
            self.level_up_callback(self.current_level)

        return self.current_level > previous_level

    def get_spawn_interval(self):
        level_data = self.get_current_level_data()
        return level_data.get("enemy_spawn_interval", config.ENEMY_SPAWN_INTERVAL)

    def get_enemy_speed_range(self):
        level_data = self.get_current_level_data()
        return (
            level_data.get("enemy_min_speed", config.ENEMY_MIN_SPEED),
            level_data.get("enemy_max_speed", config.ENEMY_MAX_SPEED)
        )

    def select_enemy_type(self):
        level_data = self.get_current_level_data()
        enemy_types = level_data.get("enemy_types", {config.ENEMY_TYPE_STRAIGHT: 1.0})

        import random
        total = sum(enemy_types.values())
        r = random.uniform(0, total)
        cumulative = 0

        for enemy_type, weight in enemy_types.items():
            cumulative += weight
            if r <= cumulative:
                return enemy_type

        return config.ENEMY_TYPE_STRAIGHT

    def get_level_color(self):
        level_data = self.get_current_level_data()
        return level_data.get("color", (100, 200, 100))

    def get_level_name(self):
        level_data = self.get_current_level_data()
        return level_data.get("name", "未知")

    def set_level_up_callback(self, callback):
        self.level_up_callback = callback
