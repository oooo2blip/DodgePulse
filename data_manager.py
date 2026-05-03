import json
import os
import config


class GameData:
    def __init__(self):
        self.high_score = 0
        self.total_games = 0
        self.total_score = 0
        self.best_level_reached = 0
        
    def get_average_score(self):
        if self.total_games > 0:
            return self.total_score / self.total_games
        return 0
        
    def to_dict(self):
        return {
            "high_score": self.high_score,
            "total_games": self.total_games,
            "total_score": self.total_score,
            "best_level_reached": self.best_level_reached
        }
        
    @classmethod
    def from_dict(cls, data):
        game_data = cls()
        game_data.high_score = data.get("high_score", 0)
        game_data.total_games = data.get("total_games", 0)
        game_data.total_score = data.get("total_score", 0)
        game_data.best_level_reached = data.get("best_level_reached", 0)
        return game_data


class DataManager:
    def __init__(self, data_file=None):
        if data_file is None:
            data_file = config.DATA_FILE
        self.data_file = data_file
        self.game_data = self._load_data()
        
    def _load_data(self):
        if os.path.exists(self.data_file):
            try:
                with open(self.data_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    return GameData.from_dict(data)
            except (json.JSONDecodeError, IOError):
                pass
        return GameData()
        
    def _save_data(self):
        try:
            with open(self.data_file, 'w', encoding='utf-8') as f:
                json.dump(self.game_data.to_dict(), f, ensure_ascii=False, indent=2)
        except IOError:
            pass
            
    def record_game(self, score, level_reached):
        self.game_data.total_games += 1
        self.game_data.total_score += score
        
        if score > self.game_data.high_score:
            self.game_data.high_score = score
            
        if level_reached > self.game_data.best_level_reached:
            self.game_data.best_level_reached = level_reached
            
        self._save_data()
        
    def get_high_score(self):
        return self.game_data.high_score
        
    def get_total_games(self):
        return self.game_data.total_games
        
    def get_total_score(self):
        return self.game_data.total_score
        
    def get_average_score(self):
        return self.game_data.get_average_score()
        
    def get_best_level_reached(self):
        return self.game_data.best_level_reached
        
    def reset_all_data(self):
        self.game_data = GameData()
        self._save_data()
        
    def get_stats_dict(self):
        return {
            "high_score": self.game_data.high_score,
            "total_games": self.game_data.total_games,
            "total_score": self.game_data.total_score,
            "average_score": round(self.game_data.get_average_score(), 2),
            "best_level_reached": self.game_data.best_level_reached
        }
