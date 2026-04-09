from cyber_risk_quant_agent.engine import CyberRiskQuantEngine
from cyber_risk_quant_agent.models import CyberRiskQuantRequest


def test_engine_quantifies_critical_scenario() -> None:
    request = CyberRiskQuantRequest.model_validate(
        {
            "organization_id": "org-1",
            "analysis_period_months": 12,
            "currency": "USD",
            "scenarios": [
                {
                    "scenario_id": "SCN-CRIT",
                    "scenario_name": "Critical ERP breach",
                    "business_unit": "Finance",
                    "asset_value": 3000000,
                    "data_sensitivity": "critical",
                    "internet_exposed": True,
                    "control_maturity": 1.8,
                    "threat_event_frequency": 8.0,
                    "vulnerability_score": 0.75,
                    "primary_loss_factors": {
                        "response_cost": 250000,
                        "productivity_loss": 700000,
                        "replacement_cost": 150000
                    },
                    "secondary_loss_factors": {
                        "fines_and_judgments": 350000,
                        "reputation_loss": 900000,
                        "customer_remediation": 240000
                    }
                }
            ]
        }
    )

    insight = CyberRiskQuantEngine().analyze(request)[0]

    assert insight.risk_level == "critical"
    assert insight.annualized_loss_expectancy > 1_000_000
    assert any(item.recommendation_type == "reduce_exposure" for item in insight.recommendations)


def test_engine_can_return_low_risk_monitoring_case() -> None:
    request = CyberRiskQuantRequest.model_validate(
        {
            "organization_id": "org-2",
            "analysis_period_months": 12,
            "currency": "USD",
            "scenarios": [
                {
                    "scenario_id": "SCN-LOW",
                    "scenario_name": "Internal wiki defacement",
                    "business_unit": "IT",
                    "asset_value": 1500000,
                    "data_sensitivity": "low",
                    "internet_exposed": False,
                    "control_maturity": 4.4,
                    "threat_event_frequency": 1.2,
                    "vulnerability_score": 0.08,
                    "primary_loss_factors": {
                        "response_cost": 5000,
                        "productivity_loss": 8000,
                        "replacement_cost": 2000
                    },
                    "secondary_loss_factors": {
                        "fines_and_judgments": 0,
                        "reputation_loss": 3000,
                        "customer_remediation": 0
                    }
                }
            ]
        }
    )

    insight = CyberRiskQuantEngine().analyze(request)[0]

    assert insight.risk_level == "low"
    assert insight.recommendations[0].recommendation_type == "monitor"
