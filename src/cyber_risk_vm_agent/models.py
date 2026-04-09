from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, Field, field_validator, model_validator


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

    def weakest_controls(self, limit: int = 3) -> list[str]:
        control_map = {
            "asset discovery": self.asset_discovery_coverage,
            "endpoint detection": self.endpoint_detection_coverage,
            "logging": self.logging_coverage,
            "network segmentation": self.network_segmentation_coverage,
            "identity hardening": self.identity_hardening_coverage,
            "patch automation": self.patch_automation_coverage,
            "backup resilience": self.backup_resilience_coverage,
            "key management": self.key_management_coverage,
        }
        return [name for name, _ in sorted(control_map.items(), key=lambda item: item[1])[:limit]]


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

    @field_validator("asset_id", "asset_name", "business_unit", "owner")
    @classmethod
    def strip_required_text(cls, value: str) -> str:
        stripped = value.strip()
        if not stripped:
            raise ValueError("value must not be blank")
        return stripped

    @field_validator("custom_form_factor")
    @classmethod
    def normalize_custom_form_factor(cls, value: str | None) -> str | None:
        if value is None:
            return value
        return value.strip().lower().replace(" ", "_")

    @field_validator("tags")
    @classmethod
    def normalize_tags(cls, value: list[str]) -> list[str]:
        normalized: list[str] = []
        for tag in value:
            cleaned = tag.strip().lower()
            if cleaned and cleaned not in normalized:
                normalized.append(cleaned)
        return normalized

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

    @field_validator("organization_id")
    @classmethod
    def strip_organization_id(cls, value: str) -> str:
        stripped = value.strip()
        if not stripped:
            raise ValueError("organization_id must not be blank")
        return stripped

    @field_validator("currency")
    @classmethod
    def normalize_currency(cls, value: str) -> str:
        return value.strip().upper()

    @model_validator(mode="after")
    def validate_unique_asset_ids(self) -> "InventoryInsightRequest":
        asset_ids = [asset.asset_id for asset in self.assets]
        if len(asset_ids) != len(set(asset_ids)):
            raise ValueError("asset_id values must be unique within a request")
        return self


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
    sla_days: int = Field(ge=1, le=365)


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
    confidence_score: float
    top_risk_drivers: list[str]
    recommendations: list[InventoryRecommendation]


class BacklogAction(BaseModel):
    asset_id: str
    asset_name: str
    effective_form_factor: str
    priority: PriorityTier
    action_type: str
    rationale: str
    sla_days: int


class FormFactorSummary(BaseModel):
    form_factor: str
    asset_count: int
    average_risk_score: float
    critical_assets: int
    high_assets: int
    top_priority: PriorityTier


class PortfolioPosture(BaseModel):
    overall_priority: PriorityTier
    critical_assets: int
    high_assets: int
    medium_assets: int
    low_assets: int
    backlog_items: int


class AnalysisMetadata(BaseModel):
    generated_at: str
    engine_version: str
    analysis_period_days: int
    request_asset_count: int
    service_name: str


class HealthStatus(BaseModel):
    status: Literal["ok"]
    service: str
    version: str


class ReadinessStatus(BaseModel):
    status: Literal["ready"]
    service: str
    engine_version: str


class CyberRiskVmAgentResponse(BaseModel):
    organization_id: str
    currency: str
    summary: str
    metadata: AnalysisMetadata
    posture: PortfolioPosture
    total_assets: int
    critical_assets: int
    high_assets: int
    average_risk_score: float
    backlog: list[BacklogAction]
    form_factor_summary: list[FormFactorSummary]
    insights: list[InventoryAssetInsight]


CyberInventoryAgentResponse = CyberRiskVmAgentResponse
