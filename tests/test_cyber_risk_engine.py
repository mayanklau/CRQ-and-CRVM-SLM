from cyber_risk_vm_agent.engine import CyberRiskVulnerabilityEngine
from cyber_risk_vm_agent.models import InventoryInsightRequest


def test_engine_flags_ot_asset_as_critical_with_segmentation_recommendation() -> None:
    request = InventoryInsightRequest.model_validate(
        {
            "organization_id": "org-ot",
            "analysis_period_days": 30,
            "currency": "USD",
            "assets": [
                {
                    "asset_id": "OT-1",
                    "asset_name": "Refinery controller",
                    "form_factor": "ot",
                    "business_unit": "Operations",
                    "owner": "Plant Engineering",
                    "environment": "on_prem",
                    "criticality": "mission_critical",
                    "data_classification": "regulated",
                    "uptime_sensitivity": "critical",
                    "internet_exposed": False,
                    "remote_access_enabled": True,
                    "crown_jewel": True,
                    "asset_value": 7000000,
                    "patch_latency_days": 90,
                    "known_critical_vulnerabilities": 1,
                    "known_high_vulnerabilities": 5,
                    "open_findings": 10,
                    "external_attack_surface": 1,
                    "privileged_access_count": 8,
                    "dependency_count": 10,
                    "recovery_time_objective_hours": 12,
                    "security_controls": {
                        "asset_discovery_coverage": 0.4,
                        "endpoint_detection_coverage": 0.35,
                        "logging_coverage": 0.4,
                        "network_segmentation_coverage": 0.25,
                        "identity_hardening_coverage": 0.55,
                        "patch_automation_coverage": 0.15,
                        "backup_resilience_coverage": 0.45,
                        "key_management_coverage": 0.50
                    },
                    "form_factor_signals": {
                        "safety_impact": True,
                        "legacy_protocols_exposed": True,
                        "flat_network": True
                    }
                }
            ]
        }
    )

    insight = CyberRiskVulnerabilityEngine().analyze(request)[0]

    assert insight.priority_tier == "critical"
    assert insight.risk_score >= 80
    assert any(item.recommendation_type == "segment_network" for item in insight.recommendations)


def test_engine_adds_crypto_custody_recommendation() -> None:
    request = InventoryInsightRequest.model_validate(
        {
            "organization_id": "org-crypto",
            "analysis_period_days": 30,
            "currency": "USD",
            "assets": [
                {
                    "asset_id": "CRYPTO-1",
                    "asset_name": "Custody orchestrator",
                    "form_factor": "crypto",
                    "business_unit": "Treasury",
                    "owner": "Wallet Ops",
                    "environment": "custodial",
                    "criticality": "high",
                    "data_classification": "secret",
                    "uptime_sensitivity": "high",
                    "internet_exposed": True,
                    "remote_access_enabled": True,
                    "crown_jewel": True,
                    "asset_value": 8000000,
                    "patch_latency_days": 16,
                    "known_critical_vulnerabilities": 1,
                    "known_high_vulnerabilities": 2,
                    "open_findings": 6,
                    "external_attack_surface": 4,
                    "privileged_access_count": 8,
                    "dependency_count": 4,
                    "recovery_time_objective_hours": 2,
                    "security_controls": {
                        "asset_discovery_coverage": 0.8,
                        "endpoint_detection_coverage": 0.55,
                        "logging_coverage": 0.62,
                        "network_segmentation_coverage": 0.60,
                        "identity_hardening_coverage": 0.64,
                        "patch_automation_coverage": 0.48,
                        "backup_resilience_coverage": 0.56,
                        "key_management_coverage": 0.35
                    },
                    "form_factor_signals": {
                        "hot_wallet_enabled": True,
                        "smart_contract_exposure": True,
                        "offline_signing_enabled": False,
                        "internet_reachable_admin_plane": True
                    }
                }
            ]
        }
    )

    insight = CyberRiskVulnerabilityEngine().analyze(request)[0]

    assert insight.priority_tier in {"critical", "high"}
    assert any(item.recommendation_type == "harden_crypto_custody" for item in insight.recommendations)
    assert all(item.sla_days > 0 for item in insight.recommendations)
