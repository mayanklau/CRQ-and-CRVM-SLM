from fastapi.testclient import TestClient

from cyber_risk_vm_agent.api import app


def test_health_and_agent_endpoints() -> None:
    client = TestClient(app)

    health_response = client.get("/health")
    assert health_response.status_code == 200
    assert health_response.json()["status"] == "ok"

    payload = {
        "organization_id": "org-api",
        "analysis_period_days": 30,
        "currency": "usd",
        "assets": [
            {
                "asset_id": "IT-API-1",
                "asset_name": "Internet gateway",
                "form_factor": "it",
                "business_unit": "Security",
                "owner": "Network Team",
                "environment": "cloud",
                "criticality": "high",
                "data_classification": "confidential",
                "uptime_sensitivity": "high",
                "internet_exposed": True,
                "remote_access_enabled": True,
                "crown_jewel": False,
                "asset_value": 1250000,
                "patch_latency_days": 25,
                "known_critical_vulnerabilities": 1,
                "known_high_vulnerabilities": 2,
                "open_findings": 3,
                "external_attack_surface": 3,
                "privileged_access_count": 6,
                "dependency_count": 4,
                "recovery_time_objective_hours": 6,
                "security_controls": {
                    "asset_discovery_coverage": 0.7,
                    "endpoint_detection_coverage": 0.6,
                    "logging_coverage": 0.66,
                    "network_segmentation_coverage": 0.61,
                    "identity_hardening_coverage": 0.64,
                    "patch_automation_coverage": 0.55,
                    "backup_resilience_coverage": 0.72,
                    "key_management_coverage": 0.7,
                },
            }
        ],
    }

    run_response = client.post("/v1/risk/agent:run", json=payload)
    assert run_response.status_code == 200
    body = run_response.json()
    assert body["currency"] == "USD"
    assert body["metadata"]["service_name"] == "Cyber Risk VM Agent"
    assert body["backlog"]


def test_duplicate_asset_ids_are_rejected() -> None:
    client = TestClient(app)
    payload = {
        "organization_id": "org-dup",
        "analysis_period_days": 30,
        "currency": "USD",
        "assets": [
            {
                "asset_id": "DUP-1",
                "asset_name": "Asset one",
                "form_factor": "it",
                "business_unit": "Ops",
                "owner": "Ops Team",
                "environment": "cloud",
                "criticality": "high",
                "data_classification": "internal",
                "uptime_sensitivity": "high",
                "internet_exposed": True,
                "remote_access_enabled": False,
                "crown_jewel": False,
                "asset_value": 1000,
                "patch_latency_days": 1,
                "known_critical_vulnerabilities": 0,
                "known_high_vulnerabilities": 0,
                "open_findings": 0,
                "external_attack_surface": 0,
                "privileged_access_count": 1,
                "dependency_count": 1,
                "recovery_time_objective_hours": 24,
                "security_controls": {
                    "asset_discovery_coverage": 0.8,
                    "endpoint_detection_coverage": 0.8,
                    "logging_coverage": 0.8,
                    "network_segmentation_coverage": 0.8,
                    "identity_hardening_coverage": 0.8,
                    "patch_automation_coverage": 0.8,
                    "backup_resilience_coverage": 0.8,
                    "key_management_coverage": 0.8,
                },
            },
            {
                "asset_id": "DUP-1",
                "asset_name": "Asset two",
                "form_factor": "it",
                "business_unit": "Ops",
                "owner": "Ops Team",
                "environment": "cloud",
                "criticality": "high",
                "data_classification": "internal",
                "uptime_sensitivity": "high",
                "internet_exposed": True,
                "remote_access_enabled": False,
                "crown_jewel": False,
                "asset_value": 1000,
                "patch_latency_days": 1,
                "known_critical_vulnerabilities": 0,
                "known_high_vulnerabilities": 0,
                "open_findings": 0,
                "external_attack_surface": 0,
                "privileged_access_count": 1,
                "dependency_count": 1,
                "recovery_time_objective_hours": 24,
                "security_controls": {
                    "asset_discovery_coverage": 0.8,
                    "endpoint_detection_coverage": 0.8,
                    "logging_coverage": 0.8,
                    "network_segmentation_coverage": 0.8,
                    "identity_hardening_coverage": 0.8,
                    "patch_automation_coverage": 0.8,
                    "backup_resilience_coverage": 0.8,
                    "key_management_coverage": 0.8,
                },
            },
        ],
    }

    response = client.post("/v1/risk/agent:run", json=payload)
    assert response.status_code == 422
