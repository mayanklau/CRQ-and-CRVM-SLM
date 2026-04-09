from dataclasses import dataclass


@dataclass(frozen=True)
class InventoryRiskConfig:
    critical_risk_score: float = 80.0
    high_risk_score: float = 65.0
    medium_risk_score: float = 45.0
    critical_asset_threshold: int = 3
