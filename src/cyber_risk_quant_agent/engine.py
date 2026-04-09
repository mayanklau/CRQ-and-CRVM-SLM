from __future__ import annotations

from .config import CyberRiskConfig
from .models import (
    CyberRiskInsight,
    CyberRiskQuantRequest,
    CyberRiskScenario,
    MitigationRecommendation,
)


SENSITIVITY_MULTIPLIER = {
    "low": 0.8,
    "medium": 1.0,
    "high": 1.25,
    "critical": 1.6,
}


class CyberRiskQuantEngine:
    def __init__(self, config: CyberRiskConfig | None = None) -> None:
        self.config = config or CyberRiskConfig()

    def analyze(self, request: CyberRiskQuantRequest) -> list[CyberRiskInsight]:
        return [self._analyze_scenario(scenario) for scenario in request.scenarios]

    def _analyze_scenario(self, scenario: CyberRiskScenario) -> CyberRiskInsight:
        exposure_factor = self._compute_exposure_factor(scenario)
        control_gap_index = max(0.0, 1.0 - (scenario.control_maturity / 5.0))
        probable_loss_magnitude = (
            scenario.primary_loss_factors.total() + scenario.secondary_loss_factors.total()
        ) * exposure_factor
        annualized_loss_expectancy = probable_loss_magnitude * scenario.threat_event_frequency * scenario.vulnerability_score
        value_at_risk_95 = probable_loss_magnitude * (1.35 + control_gap_index)
        loss_exceedance_ratio = annualized_loss_expectancy / max(scenario.asset_value, 1.0)
        risk_level = self._classify_risk(annualized_loss_expectancy, value_at_risk_95, scenario.control_maturity)
        recommendations = self._build_recommendations(scenario, risk_level, control_gap_index, loss_exceedance_ratio)
        return CyberRiskInsight(
            scenario_id=scenario.scenario_id,
            scenario_name=scenario.scenario_name,
            business_unit=scenario.business_unit,
            risk_level=risk_level,
            annualized_loss_expectancy=round(annualized_loss_expectancy, 2),
            probable_loss_magnitude=round(probable_loss_magnitude, 2),
            value_at_risk_95=round(value_at_risk_95, 2),
            control_gap_index=round(control_gap_index, 2),
            exposure_factor=round(exposure_factor, 2),
            loss_exceedance_ratio=round(loss_exceedance_ratio, 4),
            recommendations=recommendations,
        )

    def _compute_exposure_factor(self, scenario: CyberRiskScenario) -> float:
        exposure = SENSITIVITY_MULTIPLIER[scenario.data_sensitivity]
        if scenario.internet_exposed:
            exposure += 0.2
        exposure += scenario.vulnerability_score * 0.6
        exposure += max(0.0, (3.0 - scenario.control_maturity)) * 0.1
        return exposure

    def _classify_risk(self, annualized_loss_expectancy: float, value_at_risk_95: float, control_maturity: float) -> str:
        if (
            annualized_loss_expectancy >= self.config.critical_expected_loss_threshold
            or (value_at_risk_95 >= 2_000_000 and control_maturity < self.config.control_maturity_floor)
        ):
            return "critical"
        if annualized_loss_expectancy >= self.config.high_expected_loss_threshold or value_at_risk_95 >= 1_000_000:
            return "high"
        if annualized_loss_expectancy >= 100_000:
            return "moderate"
        return "low"

    def _build_recommendations(
        self,
        scenario: CyberRiskScenario,
        risk_level: str,
        control_gap_index: float,
        loss_exceedance_ratio: float,
    ) -> list[MitigationRecommendation]:
        recommendations: list[MitigationRecommendation] = []
        if risk_level == "critical":
            recommendations.append(
                MitigationRecommendation(
                    priority="critical",
                    recommendation_type="reduce_exposure",
                    message=(
                        f"Reduce attack surface for {scenario.scenario_id} immediately; "
                        f"expected loss is materially above tolerance for {scenario.business_unit}."
                    ),
                )
            )
        if control_gap_index >= 0.4:
            recommendations.append(
                MitigationRecommendation(
                    priority="high" if risk_level in {"critical", "high"} else "medium",
                    recommendation_type="strengthen_controls",
                    message=(
                        f"Raise control maturity for {scenario.scenario_id}; current maturity "
                        f"of {scenario.control_maturity:.1f}/5 leaves a significant control gap."
                    ),
                )
            )
        if loss_exceedance_ratio >= self.config.elevated_var_ratio:
            recommendations.append(
                MitigationRecommendation(
                    priority="high",
                    recommendation_type="transfer_risk",
                    message=(
                        f"Review cyber insurance or contractual transfer mechanisms for {scenario.scenario_id}; "
                        "modeled annualized loss is high relative to asset value."
                    ),
                )
            )
        if scenario.internet_exposed and scenario.vulnerability_score >= 0.5:
            recommendations.append(
                MitigationRecommendation(
                    priority="medium",
                    recommendation_type="improve_detection",
                    message=(
                        f"Increase monitoring and detection coverage for {scenario.scenario_id}; "
                        "internet exposure and vulnerability indicators elevate event likelihood."
                    ),
                )
            )
        if not recommendations:
            recommendations.append(
                MitigationRecommendation(
                    priority="low",
                    recommendation_type="monitor",
                    message=f"Continue quarterly monitoring for {scenario.scenario_id}; current modeled cyber risk is within expected bounds.",
                )
            )
        return recommendations
