from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, Field, field_validator


class InventoryRecord(BaseModel):
    sku: str = Field(min_length=1)
    product_name: str = Field(min_length=1)
    category: str = Field(default="uncategorized")
    on_hand: int = Field(ge=0)
    on_order: int = Field(default=0, ge=0)
    reserved: int = Field(default=0, ge=0)
    unit_cost: float = Field(gt=0)
    price: float = Field(gt=0)
    lead_time_days: int = Field(gt=0)
    holding_cost_per_unit_per_day: float = Field(gt=0)
    ordering_cost: float = Field(gt=0)
    target_service_level: float = Field(default=0.95, gt=0.5, lt=0.999)
    daily_sales_history: list[float] = Field(min_length=1)

    @field_validator("daily_sales_history")
    @classmethod
    def validate_sales_history(cls, value: list[float]) -> list[float]:
        if any(point < 0 for point in value):
            raise ValueError("daily_sales_history cannot contain negative values")
        if max(value) == 0:
            raise ValueError("daily_sales_history must include at least one non-zero value")
        return value


class InventoryInsightRequest(BaseModel):
    warehouse_id: str = Field(default="default-warehouse")
    planning_horizon_days: int = Field(default=30, gt=0)
    records: list[InventoryRecord] = Field(min_length=1)


class ActionRecommendation(BaseModel):
    action_type: Literal["reorder", "expedite", "monitor", "defer_purchase", "investigate_demand"]
    priority: Literal["critical", "high", "medium", "low"]
    message: str


class InventoryInsight(BaseModel):
    sku: str
    product_name: str
    category: str
    status: Literal["critical", "warning", "healthy", "excess"]
    available_inventory: int
    average_daily_demand: float
    demand_volatility: float
    days_of_cover: float
    lead_time_demand: float
    safety_stock: float
    reorder_point: float
    suggested_order_quantity: int
    annualized_holding_cost: float
    stockout_risk_score: float
    anomaly_detected: bool
    anomaly_reason: str | None = None
    recommendations: list[ActionRecommendation]


class AgentAction(BaseModel):
    sku: str
    priority: Literal["critical", "high", "medium", "low"]
    action_type: str
    rationale: str


class AgentResponse(BaseModel):
    warehouse_id: str
    summary: str
    action_count: int
    critical_sku_count: int
    excess_sku_count: int
    actions: list[AgentAction]
    insights: list[InventoryInsight]
