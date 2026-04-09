from __future__ import annotations

from collections import defaultdict

from .engine import CyberInventoryInsightEngine
from .models import (
    BacklogAction,
    CyberInventoryAgentResponse,
    FormFactorSummary,
    InventoryAssetInsight,
    InventoryInsightRequest,
)


PRIORITY_ORDER = {"critical": 0, "high": 1, "medium": 2, "low": 3}


class CyberInventoryInsightAgent:
    def __init__(self, engine: CyberInventoryInsightEngine | None = None) -> None:
        self.engine = engine or CyberInventoryInsightEngine()

    def run(self, request: InventoryInsightRequest) -> CyberInventoryAgentResponse:
        insights = self.engine.analyze(request)
        backlog = self._build_backlog(insights)
        critical_assets = sum(1 for item in insights if item.priority_tier == "critical")
        high_assets = sum(1 for item in insights if item.priority_tier == "high")
        average_risk_score = round(sum(item.risk_score for item in insights) / len(insights), 2)
        form_factor_summary = self._summarize_form_factors(insights)
        summary = self._build_summary(request.organization_id, insights, critical_assets, high_assets, average_risk_score)
        return CyberInventoryAgentResponse(
            organization_id=request.organization_id,
            currency=request.currency.upper(),
            summary=summary,
            total_assets=len(insights),
            critical_assets=critical_assets,
            high_assets=high_assets,
            average_risk_score=average_risk_score,
            backlog=backlog,
            form_factor_summary=form_factor_summary,
            insights=insights,
        )

    def _build_backlog(self, insights: list[InventoryAssetInsight]) -> list[BacklogAction]:
        backlog: list[BacklogAction] = []
        for insight in insights:
            for recommendation in insight.recommendations:
                backlog.append(
                    BacklogAction(
                        asset_id=insight.asset_id,
                        asset_name=insight.asset_name,
                        effective_form_factor=insight.effective_form_factor,
                        priority=recommendation.priority,
                        action_type=recommendation.recommendation_type,
                        rationale=recommendation.message,
                    )
                )
        backlog.sort(key=lambda item: (PRIORITY_ORDER[item.priority], item.asset_id, item.action_type))
        return backlog

    def _summarize_form_factors(self, insights: list[InventoryAssetInsight]) -> list[FormFactorSummary]:
        buckets: dict[str, list[InventoryAssetInsight]] = defaultdict(list)
        for insight in insights:
            buckets[insight.effective_form_factor].append(insight)

        summaries: list[FormFactorSummary] = []
        for form_factor, items in sorted(buckets.items()):
            summaries.append(
                FormFactorSummary(
                    form_factor=form_factor,
                    asset_count=len(items),
                    average_risk_score=round(sum(item.risk_score for item in items) / len(items), 2),
                    critical_assets=sum(1 for item in items if item.priority_tier == "critical"),
                    high_assets=sum(1 for item in items if item.priority_tier == "high"),
                )
            )
        return summaries

    def _build_summary(
        self,
        organization_id: str,
        insights: list[InventoryAssetInsight],
        critical_assets: int,
        high_assets: int,
        average_risk_score: float,
    ) -> str:
        top_asset = insights[0]
        return (
            f"Organization {organization_id} analyzed across {len(insights)} cyber inventory assets. "
            f"Average risk score is {average_risk_score:.2f}, with {critical_assets} critical and {high_assets} high-priority assets. "
            f"Top remediation focus is {top_asset.asset_id} ({top_asset.effective_form_factor}) at risk score {top_asset.risk_score:.2f}."
        )
