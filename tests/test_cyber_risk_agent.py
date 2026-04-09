from cyber_risk_quant_agent.agent import CyberRiskQuantAgent
from cyber_risk_quant_agent.models import CyberRiskQuantRequest


def test_agent_returns_summary_and_actions() -> None:
    request = CyberRiskQuantRequest.model_validate(
        {
            "organization_id": "org-1",
            "analysis_period_months": 12,
            "currency": "usd",
            "scenarios": [
                {
                    "scenario_id": "SCN-1",
                    "scenario_name": "Ransomware",
                    "business_unit": "Operations",
                    "asset_value": 5000000,
                    "data_sensitivity": "critical",
                    "internet_exposed": True,
                    "control_maturity": 2.0,
                    "threat_event_frequency": 6.0,
                    "vulnerability_score": 0.7,
                    "primary_loss_factors": {
                        "response_cost": 200000,
                        "productivity_loss": 600000,
                        "replacement_cost": 300000
                    },
                    "secondary_loss_factors": {
                        "fines_and_judgments": 150000,
                        "reputation_loss": 500000,
                        "customer_remediation": 150000
                    }
                }
            ]
        }
    )

    response = CyberRiskQuantAgent().run(request)

    assert response.currency == "USD"
    assert "Organization org-1 analyzed across 1 cyber scenarios." in response.summary
    assert response.actions
    assert response.insights[0].risk_level in {"critical", "high"}
