from dataclasses import dataclass

@dataclass
class RoutineItem:
    id: int
    name: str
    target: str
    type: str  # "TARGET" or "LIMIT"
    goal_seconds: int
    elapsed_seconds: int = 0

    @property
    def is_goal_reached(self) -> bool:
        if self.type == "TARGET":
            return self.elapsed_seconds >= self.goal_seconds
        else:  # LIMIT
            return self.elapsed_seconds > self.goal_seconds

    @property
    def progress_ratio(self) -> float:
        if self.goal_seconds <= 0:
            return 0.0
        return min(1.0, self.elapsed_seconds / self.goal_seconds)
