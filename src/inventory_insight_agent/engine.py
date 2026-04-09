from __future__ import annotations

from .config import InventoryRiskConfig
from .models import (
    InventoryAsset,
    InventoryAssetInsight,
    InventoryInsightRequest,
    InventoryRecommendation,
)


FORM_FACTOR_WEIGHT = {
    "it": 1.0,
    "ot": 1.18,
    "crypto": 1.26,
    "cloud": 1.05,
    "saas": 0.92,
    "identity": 1.08,
    "iot": 1.12,
    "data": 1.1,
    "third_party": 0.95,
    "custom": 1.0,
}

CRITICALITY_SCORE = {
    "low": 20,
    "moderate": 40,
    "high": 65,
    "mission_critical": 85,
}

DATA_CLASSIFICATION_SCORE = {
    "public": 5,
    "internal": 15,
    "confidential": 28,
    "regulated": 38,
    "secret": 48,
}

UPTIME_SCORE = {
    "low": 10,
    "medium": 25,
    "high": 40,
    "critical": 55,
}


class CyberInventoryInsightEngine:
    def __init__(self, config: InventoryRiskConfig | None = None) -> None:
        self.config = config or InventoryRiskConfig()

    def analyze(self, request: InventoryInsightRequest) -> list[InventoryAssetInsight]:
        insights = [self._analyze_asset(asset) for asset in request.assets]
        insights.sort(key=lambda item: (-item.risk_score, item.asset_id))
        return insights

    def _analyze_asset(self, asset: InventoryAsset) -> InventoryAssetInsight:
        exposure = self._exposure_score(asset)
        hygiene = self._hygiene_score(asset)
        blast_radius = self._blast_radius_score(asset)
        operational_impact = self._operational_impact_score(asset)
        resilience_gap = self._resilience_gap_score(asset)
        control_strength = round(asset.security_controls.average() * 100, 2)
        risk_score = min(
            100.0,
            round(
                exposure * 0.27
                + hygiene * 0.18
                + blast_radius * 0.22
                + operational_impact * 0.18
                + resilience_gap * 0.15,
                2,
            ),
        )
        if asset.form_factor == "ot" and asset.form_factor_signals.safety_impact:
            risk_score = min(risk_score + 6.0, 100.0)
        if asset.form_factor == "crypto" and asset.form_factor_signals.hot_wallet_enabled:
            risk_score = min(risk_score + 4.0, 100.0)
        priority_tier = self._priority_tier(risk_score)
        top_risk_drivers = self._risk_drivers(asset, exposure, hygiene, blast_radius, resilience_gap)
        recommendations = self._recommendations(asset, priority_tier, hygiene, resilience_gap)

        return InventoryAssetInsight(
            asset_id=asset.asset_id,
            asset_name=asset.asset_name,
            form_factor=asset.form_factor,
            effective_form_factor=asset.custom_form_factor or asset.form_factor,
            business_unit=asset.business_unit,
            priority_tier=priority_tier,
            risk_score=risk_score,
            exposure_score=round(exposure, 2),
            hygiene_score=round(hygiene, 2),
            blast_radius_score=round(blast_radius, 2),
            operational_impact_score=round(operational_impact, 2),
            resilience_gap_score=round(resilience_gap, 2),
            control_strength_score=control_strength,
            top_risk_drivers=top_risk_drivers,
            recommendations=recommendations,
        )

    def _exposure_score(self, asset: InventoryAsset) -> float:
        score = 8 + FORM_FACTOR_WEIGHT[asset.form_factor] * 14
        if asset.internet_exposed:
            score += 18
        if asset.remote_access_enabled:
            score += 10
        if asset.form_factor_signals.internet_reachable_admin_plane:
            score += 10
        score += min(asset.external_attack_surface * 3, 15)
        score += min(asset.known_critical_vulnerabilities * 8, 24)
        score += min(asset.known_high_vulnerabilities * 3, 15)
        score += min(asset.privileged_access_count * 1.4, 14)
        if asset.crown_jewel:
            score += 10
        if asset.form_factor == "ot" and asset.form_factor_signals.legacy_protocols_exposed:
            score += 8
        if asset.form_factor == "crypto" and asset.form_factor_signals.hot_wallet_enabled:
            score += 10
        if asset.form_factor == "crypto" and asset.form_factor_signals.smart_contract_exposure:
            score += 8
        return min(score, 100.0)

    def _hygiene_score(self, asset: InventoryAsset) -> float:
        control_penalty = (1 - asset.security_controls.average()) * 45
        patch_penalty = min(asset.patch_latency_days * 0.6, 24)
        finding_penalty = min(asset.open_findings * 1.5, 18)
        score = control_penalty + patch_penalty + finding_penalty
        if asset.form_factor == "ot" and asset.form_factor_signals.flat_network:
            score += 10
        if asset.form_factor == "crypto" and not asset.form_factor_signals.offline_signing_enabled:
            score += 12
        if asset.form_factor == "crypto" and asset.security_controls.key_management_coverage < 0.6:
            score += 10
        return min(score, 100.0)

    def _blast_radius_score(self, asset: InventoryAsset) -> float:
        score = (
            CRITICALITY_SCORE[asset.criticality] * 0.42
            + DATA_CLASSIFICATION_SCORE[asset.data_classification] * 0.32
            + min(asset.dependency_count * 3, 20)
        )
        if asset.crown_jewel:
            score += 12
        if asset.form_factor_signals.safety_impact:
            score += 14
        return min(score, 100.0)

    def _operational_impact_score(self, asset: InventoryAsset) -> float:
        score = (
            UPTIME_SCORE[asset.uptime_sensitivity] * 0.65
            + CRITICALITY_SCORE[asset.criticality] * 0.25
            + min((72 / asset.recovery_time_objective_hours), 12)
        )
        if asset.form_factor == "ot" and asset.form_factor_signals.safety_impact:
            score += 12
        if asset.form_factor == "crypto" and asset.environment == "custodial":
            score += 8
        return min(score, 100.0)

    def _resilience_gap_score(self, asset: InventoryAsset) -> float:
        backup_gap = (1 - asset.security_controls.backup_resilience_coverage) * 30
        logging_gap = (1 - asset.security_controls.logging_coverage) * 18
        detection_gap = (1 - asset.security_controls.endpoint_detection_coverage) * 18
        score = backup_gap + logging_gap + detection_gap
        if asset.form_factor == "crypto" and asset.form_factor_signals.hot_wallet_enabled:
            score += 10
        return min(score, 100.0)

    def _priority_tier(self, risk_score: float) -> str:
        if risk_score >= self.config.critical_risk_score:
            return "critical"
        if risk_score >= self.config.high_risk_score:
            return "high"
        if risk_score >= self.config.medium_risk_score:
            return "medium"
        return "low"

    def _risk_drivers(
        self,
        asset: InventoryAsset,
        exposure: float,
        hygiene: float,
        blast_radius: float,
        resilience_gap: float,
    ) -> list[str]:
        drivers: list[str] = []
        if exposure >= 70:
            drivers.append("High external exposure and privilege concentration.")
        if hygiene >= 60:
            drivers.append("Control coverage and patch hygiene are materially below target.")
        if blast_radius >= 65:
            drivers.append("Compromise would have broad business or regulatory impact.")
        if resilience_gap >= 50:
            drivers.append("Recovery and detection posture would slow containment.")
        if asset.form_factor == "ot" and asset.form_factor_signals.safety_impact:
            drivers.append("OT asset has safety implications and elevated operational sensitivity.")
        if asset.form_factor == "crypto" and asset.form_factor_signals.hot_wallet_enabled:
            drivers.append("Crypto custody relies on hot-wallet exposure.")
        if not drivers:
            drivers.append("Current signals indicate manageable cyber inventory risk.")
        return drivers[:4]

    def _recommendations(
        self,
        asset: InventoryAsset,
        priority_tier: str,
        hygiene: float,
        resilience_gap: float,
    ) -> list[InventoryRecommendation]:
        recommendations: list[InventoryRecommendation] = []
        if priority_tier in {"critical", "high"}:
            recommendations.append(
                InventoryRecommendation(
                    priority="critical" if priority_tier == "critical" else "high",
                    recommendation_type="contain_exposure",
                    message=(
                        f"Reduce exposed pathways for {asset.asset_id} and tighten privileged access before the next review cycle."
                    ),
                )
            )
        if asset.patch_latency_days >= 21 or asset.known_critical_vulnerabilities > 0:
            recommendations.append(
                InventoryRecommendation(
                    priority="high" if priority_tier in {"critical", "high"} else "medium",
                    recommendation_type="accelerate_patch_program",
                    message=(
                        f"Compress patch latency for {asset.asset_id}; current backlog and vulnerability load exceed healthy operating bounds."
                    ),
                )
            )
        if asset.security_controls.asset_discovery_coverage < 0.7 or asset.security_controls.logging_coverage < 0.7:
            recommendations.append(
                InventoryRecommendation(
                    priority="medium",
                    recommendation_type="improve_visibility",
                    message=(
                        f"Improve discovery and telemetry for {asset.asset_id} so inventory drift and attack-path changes are detected earlier."
                    ),
                )
            )
        if asset.privileged_access_count >= 6 or asset.security_controls.identity_hardening_coverage < 0.7:
            recommendations.append(
                InventoryRecommendation(
                    priority="medium",
                    recommendation_type="strengthen_identity",
                    message=(
                        f"Reduce standing privilege and harden identity controls around {asset.asset_id}."
                    ),
                )
            )
        if asset.form_factor == "ot" and (
            asset.form_factor_signals.flat_network or asset.security_controls.network_segmentation_coverage < 0.7
        ):
            recommendations.append(
                InventoryRecommendation(
                    priority="high",
                    recommendation_type="segment_network",
                    message=(
                        f"Segment {asset.asset_id} from flat or legacy OT pathways to reduce lateral movement and safety risk."
                    ),
                )
            )
        if resilience_gap >= 50:
            recommendations.append(
                InventoryRecommendation(
                    priority="medium",
                    recommendation_type="improve_resilience",
                    message=(
                        f"Raise backup, detection, and recovery readiness for {asset.asset_id} to improve containment and restore speed."
                    ),
                )
            )
        if asset.form_factor == "crypto" and (
            asset.form_factor_signals.hot_wallet_enabled
            or not asset.form_factor_signals.offline_signing_enabled
            or asset.security_controls.key_management_coverage < 0.75
        ):
            recommendations.append(
                InventoryRecommendation(
                    priority="high",
                    recommendation_type="harden_crypto_custody",
                    message=(
                        f"Harden custody controls for {asset.asset_id} with stronger key management, offline signing, and reduced hot-wallet dependence."
                    ),
                )
            )
        if not recommendations:
            recommendations.append(
                InventoryRecommendation(
                    priority="low",
                    recommendation_type="monitor",
                    message=f"Continue monthly monitoring for {asset.asset_id}; current inventory risk is within expected bounds.",
                )
            )
        return recommendations
