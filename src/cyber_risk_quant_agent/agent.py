from __future__ import annotations

from .engine import CyberRiskQuantEngine
from .models import CyberRiskAction, CyberRiskAgentResponse, CyberRiskQuantRequest


PRIORITY_ORDER = {"critical": 0, "high": 1, "medium": 2, "low": 3}


class CyberRiskQuantAgent:
    def __init__(self, engine: CyberRiskQuantEngine | None = None) -> None:
        self.engine = engine or CyberRiskQuantEngine()

    def run(self, request: CyberRiskQuantRequest) -> CyberRiskAgentResponse:
        insights = self.engine.analyze(request)
        actions: list[CyberRiskAction] = []

        for insight in insights:
            for recommendation in insight.recommendations:
                actions.append(
                    CyberRiskAction(
                        scenario_id=insight.scenario_id,
                        priority=recommendation.priority,
                        action_type=recommendation.recommendation_type,
                        rationale=recommendation.message,
                    )
                )

        actions.sort(key=lambda action: (PRIORITY_ORDER[action.priority], action.scenario_id, action.action_type))
        total_ale = round(sum(insight.annualized_loss_expectancy for insight in insights), 2)
        top_var_95 = round(max((insight.value_at_risk_95 for insight in insights), default=0.0), 2)
        critical_scenarios = sum(1 for insight in insights if insight.risk_level == "critical")
        summary = self._build_summary(request.organization_id, request.currency, insights, total_ale, critical_scenarios)
        return CyberRiskAgentResponse(
            organization_id=request.organization_id,
            currency=request.currency,
            summary=summary,
            total_annualized_loss_expectancy=total_ale,
            top_value_at_risk_95=top_var_95,
            critical_scenarios=critical_scenarios,
            actions=actions,
            insights=insights,
        )

    def _build_summary(self, organization_id: str, currency: str, insights: list, total_ale: float, critical_scenarios: int) -> str:
        high_scenarios = sum(1 for insight in insights if insight.risk_level == "high")
        moderate_scenarios = sum(1 for insight in insights if insight.risk_level == "moderate")
        return (
            f"Organization {organization_id} analyzed across {len(insights)} cyber scenarios. "
            f"Modeled annualized loss expectancy is {currency} {total_ale:,.2f}, with "
            f"{critical_scenarios} critical, {high_scenarios} high, and {moderate_scenarios} moderate scenarios."
        )
