from cyber_risk_vm_agent.agent import CyberRiskVulnerabilityAgent
from cyber_risk_vm_agent.models import InventoryInsightRequest


def test_agent_returns_summary_backlog_and_custom_form_factor_rollup() -> None:
    request = InventoryInsightRequest.model_validate(
        {
            "organization_id": "org-1",
            "analysis_period_days": 30,
            "currency": "usd",
            "assets": [
                {
                    "asset_id": "IT-1",
                    "asset_name": "Identity core",
                    "form_factor": "it",
                    "business_unit": "Digital",
                    "owner": "Identity Team",
                    "environment": "cloud",
                    "criticality": "mission_critical",
                    "data_classification": "regulated",
                    "uptime_sensitivity": "critical",
                    "internet_exposed": True,
                    "remote_access_enabled": True,
                    "crown_jewel": True,
                    "asset_value": 6000000,
                    "patch_latency_days": 28,
                    "known_critical_vulnerabilities": 1,
                    "known_high_vulnerabilities": 4,
                    "open_findings": 7,
                    "external_attack_surface": 4,
                    "privileged_access_count": 9,
                    "dependency_count": 7,
                    "recovery_time_objective_hours": 4,
                    "security_controls": {
                        "asset_discovery_coverage": 0.72,
                        "endpoint_detection_coverage": 0.63,
                        "logging_coverage": 0.67,
                        "network_segmentation_coverage": 0.59,
                        "identity_hardening_coverage": 0.64,
                        "patch_automation_coverage": 0.52,
                        "backup_resilience_coverage": 0.74,
                        "key_management_coverage": 0.70
                    },
                    "form_factor_signals": {
                        "internet_reachable_admin_plane": True
                    }
                },
                {
                    "asset_id": "CUS-1",
                    "asset_name": "Warehouse robotics mesh",
                    "form_factor": "custom",
                    "custom_form_factor": "robotics",
                    "business_unit": "Logistics",
                    "owner": "Automation Team",
                    "environment": "edge",
                    "criticality": "high",
                    "data_classification": "internal",
                    "uptime_sensitivity": "high",
                    "internet_exposed": False,
                    "remote_access_enabled": True,
                    "crown_jewel": False,
                    "asset_value": 3000000,
                    "patch_latency_days": 32,
                    "known_critical_vulnerabilities": 0,
                    "known_high_vulnerabilities": 2,
                    "open_findings": 4,
                    "external_attack_surface": 1,
                    "privileged_access_count": 4,
                    "dependency_count": 6,
                    "recovery_time_objective_hours": 8,
                    "security_controls": {
                        "asset_discovery_coverage": 0.60,
                        "endpoint_detection_coverage": 0.58,
                        "logging_coverage": 0.62,
                        "network_segmentation_coverage": 0.68,
                        "identity_hardening_coverage": 0.64,
                        "patch_automation_coverage": 0.46,
                        "backup_resilience_coverage": 0.65,
                        "key_management_coverage": 0.60
                    }
                }
            ]
        }
    )

    response = CyberRiskVulnerabilityAgent().run(request)

    assert response.currency == "USD"
    assert "Organization org-1 analyzed across 2 cyber risk assets." in response.summary
    assert response.backlog
    assert response.metadata.engine_version == "1.0.0"
    assert response.posture.overall_priority in {"high", "critical"}
    assert any(item.form_factor == "robotics" for item in response.form_factor_summary)
    assert response.insights[0].risk_score >= response.insights[1].risk_score
