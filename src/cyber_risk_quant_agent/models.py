from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, Field, field_validator


class LossFactors(BaseModel):
    response_cost: float = Field(default=0, ge=0)
    productivity_loss: float = Field(default=0, ge=0)
    replacement_cost: float = Field(default=0, ge=0)
    fines_and_judgments: float = Field(default=0, ge=0)
    reputation_loss: float = Field(default=0, ge=0)
    customer_remediation: float = Field(default=0, ge=0)

    def total(self) -> float:
        return (
            self.response_cost
            + self.productivity_loss
            + self.replacement_cost
            + self.fines_and_judgments
            + self.reputation_loss
            + self.customer_remediation
        )


class CyberRiskScenario(BaseModel):
    scenario_id: str = Field(min_length=1)
    scenario_name: str = Field(min_length=1)
    business_unit: str = Field(min_length=1)
    asset_value: float = Field(gt=0)
    data_sensitivity: Literal["low", "medium", "high", "critical"]
    internet_exposed: bool = True
    control_maturity: float = Field(ge=0, le=5)
    threat_event_frequency: float = Field(gt=0, description="Expected annual event frequency")
    vulnerability_score: float = Field(ge=0, le=1)
    primary_loss_factors: LossFactors
    secondary_loss_factors: LossFactors


class CyberRiskQuantRequest(BaseModel):
    organization_id: str = Field(min_length=1)
    analysis_period_months: int = Field(default=12, gt=0, le=36)
    currency: str = Field(default="USD", min_length=3, max_length=3)
    scenarios: list[CyberRiskScenario] = Field(min_length=1)

    @field_validator("currency")
    @classmethod
    def normalize_currency(cls, value: str) -> str:
        return value.upper()


class MitigationRecommendation(BaseModel):
    priority: Literal["critical", "high", "medium", "low"]
    recommendation_type: Literal["reduce_exposure", "strengthen_controls", "transfer_risk", "improve_detection", "monitor"]
    message: str


class CyberRiskInsight(BaseModel):
    scenario_id: str
    scenario_name: str
    business_unit: str
    risk_level: Literal["critical", "high", "moderate", "low"]
    annualized_loss_expectancy: float
    probable_loss_magnitude: float
    value_at_risk_95: float
    control_gap_index: float
    exposure_factor: float
    loss_exceedance_ratio: float
    recommendations: list[MitigationRecommendation]


class CyberRiskAction(BaseModel):
    scenario_id: str
    priority: Literal["critical", "high", "medium", "low"]
    action_type: str
    rationale: str


class CyberRiskAgentResponse(BaseModel):
    organization_id: str
    currency: str
    summary: str
    total_annualized_loss_expectancy: float
    top_value_at_risk_95: float
    critical_scenarios: int
    actions: list[CyberRiskAction]
    insights: list[CyberRiskInsight]
