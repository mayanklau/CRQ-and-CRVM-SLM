from __future__ import annotations

import os
from dataclasses import dataclass


@dataclass(frozen=True)
class CyberRiskVmConfig:
    critical_risk_score: float = 80.0
    high_risk_score: float = 65.0
    medium_risk_score: float = 45.0
    critical_asset_threshold: int = 3
    max_recommendations_per_asset: int = 4
    service_name: str = "Cyber Risk VM Agent"
    engine_version: str = "1.0.0"

    @classmethod
    def from_env(cls) -> "CyberRiskVmConfig":
        return cls(
            critical_risk_score=float(os.getenv("CYBER_RISK_CRITICAL_THRESHOLD", "80")),
            high_risk_score=float(os.getenv("CYBER_RISK_HIGH_THRESHOLD", "65")),
            medium_risk_score=float(os.getenv("CYBER_RISK_MEDIUM_THRESHOLD", "45")),
            critical_asset_threshold=int(os.getenv("CYBER_RISK_CRITICAL_ASSET_THRESHOLD", "3")),
            max_recommendations_per_asset=int(os.getenv("CYBER_RISK_MAX_RECOMMENDATIONS", "4")),
            service_name=os.getenv("CYBER_RISK_SERVICE_NAME", "Cyber Risk VM Agent"),
            engine_version=os.getenv("CYBER_RISK_ENGINE_VERSION", "1.0.0"),
        )
