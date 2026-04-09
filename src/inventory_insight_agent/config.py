from dataclasses import dataclass


@dataclass(frozen=True)
class EngineConfig:
    default_planning_horizon_days: int = 30
    min_history_points: int = 3
    critical_days_of_cover: float = 7.0
    low_days_of_cover: float = 14.0
    excess_cover_threshold_days: float = 45.0
