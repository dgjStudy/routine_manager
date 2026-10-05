import json
import os
from typing import List
from core.models import RoutineItem

class ConfigManager:
    def __init__(self, config_path: str = "config.json"):
        self.config_path = config_path

    def load_routines(self) -> List[RoutineItem]:
        if not os.path.exists(self.config_path):
            return []
        
        try:
            with open(self.config_path, "r", encoding="utf-8") as f:
                data = json.load(f)
                
            items = []
            for raw in data:
                items.append(RoutineItem(
                    id=raw.get("id", 0),
                    name=raw.get("name", ""),
                    target=raw.get("target", ""),
                    type=raw.get("type", "TARGET"),
                    goal_seconds=raw.get("goal_seconds", 3600),
                    elapsed_seconds=raw.get("elapsed_seconds", 0)
                ))
            return items
        except Exception:
            return []

    def save_routines(self, items: List[RoutineItem]):
        data = []
        for item in items:
            raw = {
                "id": item.id,
                "name": item.name,
                "target": item.target,
                "type": item.type,
                "goal_seconds": item.goal_seconds,
                "elapsed_seconds": item.elapsed_seconds
            }
            data.append(raw)
        
        with open(self.config_path, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
