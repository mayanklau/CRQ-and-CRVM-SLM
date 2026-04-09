from inventory_insight_agent.agent import InventoryInsightAgent
from inventory_insight_agent.models import InventoryInsightRequest


def test_agent_returns_prioritized_actions_and_summary() -> None:
    request = InventoryInsightRequest.model_validate(
        {
            "warehouse_id": "agent-wh",
            "planning_horizon_days": 30,
            "records": [
                {
                    "sku": "SKU-1",
                    "product_name": "Dock",
                    "category": "Peripherals",
                    "on_hand": 10,
                    "on_order": 0,
                    "reserved": 3,
                    "unit_cost": 10.0,
                    "price": 19.0,
                    "lead_time_days": 7,
                    "holding_cost_per_unit_per_day": 0.02,
                    "ordering_cost": 25.0,
                    "target_service_level": 0.95,
                    "daily_sales_history": [4, 5, 4, 6, 5, 5, 6],
                },
                {
                    "sku": "SKU-2",
                    "product_name": "Stand",
                    "category": "Workspace",
                    "on_hand": 300,
                    "on_order": 0,
                    "reserved": 5,
                    "unit_cost": 10.0,
                    "price": 19.0,
                    "lead_time_days": 14,
                    "holding_cost_per_unit_per_day": 0.02,
                    "ordering_cost": 25.0,
                    "target_service_level": 0.95,
                    "daily_sales_history": [2, 1, 2, 1, 2, 2, 1],
                },
            ],
        }
    )

    response = InventoryInsightAgent().run(request)

    assert "Warehouse agent-wh analyzed across 2 SKUs" in response.summary
    assert response.action_count >= 2
    assert response.actions[0].priority in {"critical", "high"}
