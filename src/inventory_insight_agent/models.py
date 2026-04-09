from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, Field, model_validator


FormFactor = Literal[
    "it",
    "ot",
    "crypto",
    "cloud",
    "saas",
    "identity",
    "iot",
    "data",
    "third_party",
    "custom",
]

PriorityTier = Literal["critical", "high", "medium", "low"]


class SecurityControlProfile(BaseModel):
    asset_discovery_coverage: float = Field(default=0.5, ge=0, le=1)
    endpoint_detection_coverage: float = Field(default=0.5, ge=0, le=1)
    logging_coverage: float = Field(default=0.5, ge=0, le=1)
    network_segmentation_coverage: float = Field(default=0.5, ge=0, le=1)
    identity_hardening_coverage: float = Field(default=0.5, ge=0, le=1)
    patch_automation_coverage: float = Field(default=0.5, ge=0, le=1)
    backup_resilience_coverage: float = Field(default=0.5, ge=0, le=1)
    key_management_coverage: float = Field(default=0.5, ge=0, le=1)

    def average(self) -> float:
        values = (
            self.asset_discovery_coverage,
            self.endpoint_detection_coverage,
            self.logging_coverage,
            self.network_segmentation_coverage,
            self.identity_hardening_coverage,
            self.patch_automation_coverage,
            self.backup_resilience_coverage,
            self.key_management_coverage,
        )
        return sum(values) / len(values)


class FormFactorSignals(BaseModel):
    safety_impact: bool = False
    legacy_protocols_exposed: bool = False
    flat_network: bool = False
    hot_wallet_enabled: bool = False
    smart_contract_exposure: bool = False
    offline_signing_enabled: bool = False
    third_party_hosting: bool = False
    internet_reachable_admin_plane: bool = False


class InventoryAsset(BaseModel):
    asset_id: str = Field(min_length=1)
    asset_name: str = Field(min_length=1)
    form_factor: FormFactor
    custom_form_factor: str | None = None
    business_unit: str = Field(min_length=1)
    owner: str = Field(min_length=1)
    environment: Literal["on_prem", "cloud", "hybrid", "edge", "custodial", "third_party"]
    criticality: Literal["low", "moderate", "high", "mission_critical"]
    data_classification: Literal["public", "internal", "confidential", "regulated", "secret"]
    uptime_sensitivity: Literal["low", "medium", "high", "critical"]
    internet_exposed: bool = True
    remote_access_enabled: bool = False
    crown_jewel: bool = False
    asset_value: float = Field(gt=0)
    patch_latency_days: int = Field(ge=0)
    known_critical_vulnerabilities: int = Field(default=0, ge=0)
    known_high_vulnerabilities: int = Field(default=0, ge=0)
    open_findings: int = Field(default=0, ge=0)
    external_attack_surface: int = Field(default=0, ge=0)
    privileged_access_count: int = Field(default=0, ge=0)
    dependency_count: int = Field(default=0, ge=0)
    recovery_time_objective_hours: float = Field(gt=0)
    security_controls: SecurityControlProfile
    form_factor_signals: FormFactorSignals = Field(default_factory=FormFactorSignals)
    tags: list[str] = Field(default_factory=list)

    @model_validator(mode="after")
    def validate_custom_form_factor(self) -> "InventoryAsset":
        if self.form_factor == "custom" and not self.custom_form_factor:
            raise ValueError("custom_form_factor is required when form_factor is 'custom'")
        return self


class InventoryInsightRequest(BaseModel):
    organization_id: str = Field(min_length=1)
    analysis_period_days: int = Field(default=30, gt=0, le=365)
    currency: str = Field(default="USD", min_length=3, max_length=3)
    assets: list[InventoryAsset] = Field(min_length=1)


class InventoryRecommendation(BaseModel):
    priority: PriorityTier
    recommendation_type: Literal[
        "contain_exposure",
        "accelerate_patch_program",
        "improve_visibility",
        "strengthen_identity",
        "segment_network",
        "improve_resilience",
        "harden_crypto_custody",
        "monitor",
    ]
    message: str


class InventoryAssetInsight(BaseModel):
    asset_id: str
    asset_name: str
    form_factor: FormFactor
    effective_form_factor: str
    business_unit: str
    priority_tier: PriorityTier
    risk_score: float
    exposure_score: float
    hygiene_score: float
    blast_radius_score: float
    operational_impact_score: float
    resilience_gap_score: float
    control_strength_score: float
    top_risk_drivers: list[str]
    recommendations: list[InventoryRecommendation]


class BacklogAction(BaseModel):
    asset_id: str
    asset_name: str
    effective_form_factor: str
    priority: PriorityTier
    action_type: str
    rationale: str


class FormFactorSummary(BaseModel):
    form_factor: str
    asset_count: int
    average_risk_score: float
    critical_assets: int
    high_assets: int


class CyberInventoryAgentResponse(BaseModel):
    organization_id: str
    currency: str
    summary: str
    total_assets: int
    critical_assets: int
    high_assets: int
    average_risk_score: float
    backlog: list[BacklogAction]
    form_factor_summary: list[FormFactorSummary]
    insights: list[InventoryAssetInsight]
