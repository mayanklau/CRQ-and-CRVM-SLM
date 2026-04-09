from __future__ import annotations

from .engine import InventoryInsightEngine
from .models import AgentAction, AgentResponse, InventoryInsightRequest


PRIORITY_ORDER = {"critical": 0, "high": 1, "medium": 2, "low": 3}


class InventoryInsightAgent:
    def __init__(self, engine: InventoryInsightEngine | None = None) -> None:
        self.engine = engine or InventoryInsightEngine()

    def run(self, request: InventoryInsightRequest) -> AgentResponse:
        insights = self.engine.analyze(request)
        actions: list[AgentAction] = []
        critical_sku_count = sum(1 for insight in insights if insight.status == "critical")
        excess_sku_count = sum(1 for insight in insights if insight.status == "excess")

        for insight in insights:
            for recommendation in insight.recommendations:
                actions.append(
                    AgentAction(
                        sku=insight.sku,
                        priority=recommendation.priority,
                        action_type=recommendation.action_type,
                        rationale=recommendation.message,
                    )
                )

        actions.sort(key=lambda action: (PRIORITY_ORDER[action.priority], action.sku, action.action_type))
        summary = self._build_summary(request.warehouse_id, insights, critical_sku_count, excess_sku_count, len(actions))

        return AgentResponse(
            warehouse_id=request.warehouse_id,
            summary=summary,
            action_count=len(actions),
            critical_sku_count=critical_sku_count,
            excess_sku_count=excess_sku_count,
            actions=actions,
            insights=insights,
        )

    def _build_summary(
        self,
        warehouse_id: str,
        insights: list,
        critical_sku_count: int,
        excess_sku_count: int,
        action_count: int,
    ) -> str:
        warning_count = sum(1 for insight in insights if insight.status == "warning")
        healthy_count = sum(1 for insight in insights if insight.status == "healthy")
        return (
            f"Warehouse {warehouse_id} analyzed across {len(insights)} SKUs. "
            f"{critical_sku_count} critical, {warning_count} warning, {healthy_count} healthy, "
            f"and {excess_sku_count} excess inventory positions identified. "
            f"The agent generated {action_count} prioritized actions."
        )
