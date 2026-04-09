from dataclasses import dataclass


@dataclass(frozen=True)
class CyberRiskConfig:
    critical_expected_loss_threshold: float = 1_000_000.0
    high_expected_loss_threshold: float = 350_000.0
    elevated_var_ratio: float = 0.20
    control_maturity_floor: float = 2.5
