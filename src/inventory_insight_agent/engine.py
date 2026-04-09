from __future__ import annotations

import math
from statistics import mean, pstdev

from .config import EngineConfig
from .models import ActionRecommendation, InventoryInsight, InventoryInsightRequest, InventoryRecord


SERVICE_LEVEL_Z_SCORE = {
    0.90: 1.28,
    0.95: 1.65,
    0.97: 1.88,
    0.98: 2.05,
    0.99: 2.33,
}


def _closest_service_z(service_level: float) -> float:
    closest_key = min(SERVICE_LEVEL_Z_SCORE, key=lambda key: abs(key - service_level))
    return SERVICE_LEVEL_Z_SCORE[closest_key]


class InventoryInsightEngine:
    def __init__(self, config: EngineConfig | None = None) -> None:
        self.config = config or EngineConfig()

    def analyze(self, request: InventoryInsightRequest) -> list[InventoryInsight]:
        return [self._analyze_record(record, request.planning_horizon_days) for record in request.records]

    def _analyze_record(self, record: InventoryRecord, planning_horizon_days: int) -> InventoryInsight:
        avg_daily_demand = mean(record.daily_sales_history)
        demand_volatility = pstdev(record.daily_sales_history) if len(record.daily_sales_history) > 1 else 0.0
        available_inventory = record.on_hand + record.on_order - record.reserved
        days_of_cover = available_inventory / avg_daily_demand if avg_daily_demand else float("inf")
        lead_time_demand = avg_daily_demand * record.lead_time_days
        safety_stock = _closest_service_z(record.target_service_level) * demand_volatility * math.sqrt(record.lead_time_days)
        reorder_point = lead_time_demand + safety_stock
        suggested_order_quantity = self._calculate_suggested_order_quantity(
            record=record,
            planning_horizon_days=planning_horizon_days,
            avg_daily_demand=avg_daily_demand,
            available_inventory=available_inventory,
        )
        annualized_holding_cost = available_inventory * record.holding_cost_per_unit_per_day * 365
        stockout_risk_score = self._calculate_stockout_risk_score(days_of_cover, reorder_point, available_inventory)
        anomaly_detected, anomaly_reason = self._detect_anomaly(record.daily_sales_history, avg_daily_demand, demand_volatility)
        status = self._determine_status(
            days_of_cover=days_of_cover,
            available_inventory=available_inventory,
            reorder_point=reorder_point,
            avg_daily_demand=avg_daily_demand,
        )
        recommendations = self._build_recommendations(
            record=record,
            status=status,
            days_of_cover=days_of_cover,
            available_inventory=available_inventory,
            reorder_point=reorder_point,
            suggested_order_quantity=suggested_order_quantity,
            anomaly_detected=anomaly_detected,
            anomaly_reason=anomaly_reason,
        )
        return InventoryInsight(
            sku=record.sku,
            product_name=record.product_name,
            category=record.category,
            status=status,
            available_inventory=available_inventory,
            average_daily_demand=round(avg_daily_demand, 2),
            demand_volatility=round(demand_volatility, 2),
            days_of_cover=round(days_of_cover, 2),
            lead_time_demand=round(lead_time_demand, 2),
            safety_stock=round(safety_stock, 2),
            reorder_point=round(reorder_point, 2),
            suggested_order_quantity=suggested_order_quantity,
            annualized_holding_cost=round(annualized_holding_cost, 2),
            stockout_risk_score=round(stockout_risk_score, 2),
            anomaly_detected=anomaly_detected,
            anomaly_reason=anomaly_reason,
            recommendations=recommendations,
        )

    def _calculate_suggested_order_quantity(
        self,
        record: InventoryRecord,
        planning_horizon_days: int,
        avg_daily_demand: float,
        available_inventory: int,
    ) -> int:
        planning_demand = avg_daily_demand * planning_horizon_days
        gap = max(planning_demand - available_inventory, 0)
        annual_demand = max(avg_daily_demand * 365, 1)
        annual_holding_cost_per_unit = record.holding_cost_per_unit_per_day * 365
        eoq = math.sqrt((2 * annual_demand * record.ordering_cost) / annual_holding_cost_per_unit)
        if gap == 0:
            return 0
        return max(math.ceil(gap), math.ceil(eoq))

    def _calculate_stockout_risk_score(self, days_of_cover: float, reorder_point: float, available_inventory: int) -> float:
        if available_inventory <= 0:
            return 100.0
        reorder_pressure = min((reorder_point / max(available_inventory, 1)) * 50, 50)
        cover_pressure = max(0.0, 50 - min(days_of_cover, 50))
        return min(reorder_pressure + cover_pressure, 100.0)

    def _detect_anomaly(self, sales_history: list[float], avg_daily_demand: float, demand_volatility: float) -> tuple[bool, str | None]:
        latest = sales_history[-1]
        if demand_volatility == 0:
            return False, None
        z_score = (latest - avg_daily_demand) / demand_volatility
        if z_score >= 2:
            return True, f"Latest demand spike is {z_score:.1f} standard deviations above average"
        if z_score <= -2:
            return True, f"Latest demand drop is {abs(z_score):.1f} standard deviations below average"
        return False, None

    def _determine_status(
        self,
        days_of_cover: float,
        available_inventory: int,
        reorder_point: float,
        avg_daily_demand: float,
    ) -> str:
        if available_inventory <= 0 or days_of_cover <= self.config.critical_days_of_cover:
            return "critical"
        if available_inventory <= reorder_point or days_of_cover <= self.config.low_days_of_cover:
            return "warning"
        if avg_daily_demand > 0 and days_of_cover >= self.config.excess_cover_threshold_days:
            return "excess"
        return "healthy"

    def _build_recommendations(
        self,
        record: InventoryRecord,
        status: str,
        days_of_cover: float,
        available_inventory: int,
        reorder_point: float,
        suggested_order_quantity: int,
        anomaly_detected: bool,
        anomaly_reason: str | None,
    ) -> list[ActionRecommendation]:
        recommendations: list[ActionRecommendation] = []
        if status == "critical":
            recommendations.append(
                ActionRecommendation(
                    action_type="expedite",
                    priority="critical",
                    message=(
                        f"Expedite replenishment for {record.sku}; available inventory is {available_inventory} units "
                        f"with only {days_of_cover:.1f} days of cover."
                    ),
                )
            )
        if status in {"critical", "warning"} and suggested_order_quantity > 0:
            recommendations.append(
                ActionRecommendation(
                    action_type="reorder",
                    priority="high" if status == "critical" else "medium",
                    message=(
                        f"Place an order for approximately {suggested_order_quantity} units. "
                        f"Current reorder point is {reorder_point:.1f} units."
                    ),
                )
            )
        if status == "excess":
            recommendations.append(
                ActionRecommendation(
                    action_type="defer_purchase",
                    priority="medium",
                    message=(
                        f"Defer new purchases for {record.sku}; inventory cover is {days_of_cover:.1f} days, "
                        "which indicates excess stock."
                    ),
                )
            )
        if anomaly_detected and anomaly_reason:
            recommendations.append(
                ActionRecommendation(
                    action_type="investigate_demand",
                    priority="medium",
                    message=f"Investigate demand signal for {record.sku}: {anomaly_reason}.",
                )
            )
        if not recommendations:
            recommendations.append(
                ActionRecommendation(
                    action_type="monitor",
                    priority="low",
                    message=f"Continue monitoring {record.sku}; inventory is currently within healthy operating bounds.",
                )
            )
        return recommendations
