from inventory_insight_agent.engine import InventoryInsightEngine
from inventory_insight_agent.models import InventoryInsightRequest


def test_engine_flags_critical_reorder_case() -> None:
    request = InventoryInsightRequest.model_validate(
        {
            "warehouse_id": "test-wh",
            "planning_horizon_days": 30,
            "records": [
                {
                    "sku": "SKU-1",
                    "product_name": "Critical Item",
                    "category": "Core",
                    "on_hand": 8,
                    "on_order": 0,
                    "reserved": 2,
                    "unit_cost": 10.0,
                    "price": 20.0,
                    "lead_time_days": 10,
                    "holding_cost_per_unit_per_day": 0.03,
                    "ordering_cost": 40.0,
                    "target_service_level": 0.95,
                    "daily_sales_history": [4, 5, 4, 5, 6, 5, 4],
                }
            ],
        }
    )

    insight = InventoryInsightEngine().analyze(request)[0]

    assert insight.status == "critical"
    assert insight.suggested_order_quantity > 0
    assert any(item.action_type == "expedite" for item in insight.recommendations)


def test_engine_flags_excess_inventory() -> None:
    request = InventoryInsightRequest.model_validate(
        {
            "warehouse_id": "test-wh",
            "planning_horizon_days": 30,
            "records": [
                {
                    "sku": "SKU-2",
                    "product_name": "Slow Mover",
                    "category": "Long Tail",
                    "on_hand": 400,
                    "on_order": 0,
                    "reserved": 10,
                    "unit_cost": 8.0,
                    "price": 15.0,
                    "lead_time_days": 15,
                    "holding_cost_per_unit_per_day": 0.02,
                    "ordering_cost": 30.0,
                    "target_service_level": 0.95,
                    "daily_sales_history": [2, 2, 1, 2, 3, 2, 2],
                }
            ],
        }
    )

    insight = InventoryInsightEngine().analyze(request)[0]

    assert insight.status == "excess"
    assert any(item.action_type == "defer_purchase" for item in insight.recommendations)
