from __future__ import annotations

from collections import defaultdict
from datetime import UTC, datetime

from .config import CyberRiskVmConfig
from .engine import CyberRiskVulnerabilityEngine
from .models import (
    AnalysisMetadata,
    BacklogAction,
    CyberRiskVmAgentResponse,
    FormFactorSummary,
    InventoryAssetInsight,
    InventoryInsightRequest,
    PortfolioPosture,
)


PRIORITY_ORDER = {"critical": 0, "high": 1, "medium": 2, "low": 3}


class CyberRiskVulnerabilityAgent:
    def __init__(
        self,
        engine: CyberRiskVulnerabilityEngine | None = None,
        config: CyberRiskVmConfig | None = None,
    ) -> None:
        self.config = config or CyberRiskVmConfig.from_env()
        self.engine = engine or CyberRiskVulnerabilityEngine(config=self.config)

    def run(self, request: InventoryInsightRequest) -> CyberRiskVmAgentResponse:
        insights = self.engine.analyze(request)
        backlog = self._build_backlog(insights)
        posture = self._build_posture(insights, len(backlog))
        critical_assets = posture.critical_assets
        high_assets = posture.high_assets
        average_risk_score = round(sum(item.risk_score for item in insights) / len(insights), 2)
        form_factor_summary = self._summarize_form_factors(insights)
        summary = self._build_summary(request.organization_id, insights, posture, average_risk_score)
        metadata = AnalysisMetadata(
            generated_at=datetime.now(UTC).isoformat(),
            engine_version=self.config.engine_version,
            analysis_period_days=request.analysis_period_days,
            request_asset_count=len(request.assets),
            service_name=self.config.service_name,
        )
        return CyberRiskVmAgentResponse(
            organization_id=request.organization_id,
            currency=request.currency,
            summary=summary,
            metadata=metadata,
            posture=posture,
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
        seen: set[tuple[str, str]] = set()
        for insight in insights:
            for recommendation in insight.recommendations:
                key = (insight.asset_id, recommendation.recommendation_type)
                if key in seen:
                    continue
                seen.add(key)
                backlog.append(
                    BacklogAction(
                        asset_id=insight.asset_id,
                        asset_name=insight.asset_name,
                        effective_form_factor=insight.effective_form_factor,
                        priority=recommendation.priority,
                        action_type=recommendation.recommendation_type,
                        rationale=recommendation.message,
                        sla_days=recommendation.sla_days,
                    )
                )
        backlog.sort(key=lambda item: (PRIORITY_ORDER[item.priority], item.sla_days, item.asset_id, item.action_type))
        return backlog

    def _build_posture(self, insights: list[InventoryAssetInsight], backlog_items: int) -> PortfolioPosture:
        priority_counts = {
            "critical": sum(1 for item in insights if item.priority_tier == "critical"),
            "high": sum(1 for item in insights if item.priority_tier == "high"),
            "medium": sum(1 for item in insights if item.priority_tier == "medium"),
            "low": sum(1 for item in insights if item.priority_tier == "low"),
        }
        if priority_counts["critical"] >= self.config.critical_asset_threshold:
            overall_priority = "critical"
        elif priority_counts["critical"] > 0 or priority_counts["high"] > 0:
            overall_priority = "high"
        elif priority_counts["medium"] > 0:
            overall_priority = "medium"
        else:
            overall_priority = "low"
        return PortfolioPosture(
            overall_priority=overall_priority,
            critical_assets=priority_counts["critical"],
            high_assets=priority_counts["high"],
            medium_assets=priority_counts["medium"],
            low_assets=priority_counts["low"],
            backlog_items=backlog_items,
        )

    def _summarize_form_factors(self, insights: list[InventoryAssetInsight]) -> list[FormFactorSummary]:
        buckets: dict[str, list[InventoryAssetInsight]] = defaultdict(list)
        for insight in insights:
            buckets[insight.effective_form_factor].append(insight)

        summaries: list[FormFactorSummary] = []
        for form_factor, items in sorted(buckets.items()):
            priorities = sorted(items, key=lambda item: PRIORITY_ORDER[item.priority_tier])
            summaries.append(
                FormFactorSummary(
                    form_factor=form_factor,
                    asset_count=len(items),
                    average_risk_score=round(sum(item.risk_score for item in items) / len(items), 2),
                    critical_assets=sum(1 for item in items if item.priority_tier == "critical"),
                    high_assets=sum(1 for item in items if item.priority_tier == "high"),
                    top_priority=priorities[0].priority_tier,
                )
            )
        return summaries

    def _build_summary(
        self,
        organization_id: str,
        insights: list[InventoryAssetInsight],
        posture: PortfolioPosture,
        average_risk_score: float,
    ) -> str:
        top_asset = insights[0]
        dominant_form_factor = max(
            self._summarize_form_factors(insights),
            key=lambda item: (item.average_risk_score, item.asset_count, -PRIORITY_ORDER[item.top_priority]),
        )
        return (
            f"Organization {organization_id} analyzed across {len(insights)} cyber risk assets. "
            f"Overall posture is {posture.overall_priority} with average risk score {average_risk_score:.2f}. "
            f"Top remediation focus is {top_asset.asset_id} ({top_asset.effective_form_factor}) at {top_asset.risk_score:.2f}. "
            f"Highest-risk form factor is {dominant_form_factor.form_factor}."
        )


CyberInventoryInsightAgent = CyberRiskVulnerabilityAgent
