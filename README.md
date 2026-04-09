# Agents Suite

This repository now includes two production-grade deterministic business agents:

- `inventory-insight-agent` for inventory planning and replenishment decisions
- `cyber-risk-quant-agent` for cyber risk quantification and action prioritization

Both are packaged as:

- a reusable Python library
- an API service built with FastAPI
- a CLI for batch analysis
- an agent wrapper that converts raw inputs into prioritized operational actions

## Inventory Insight Agent

`inventory-insight-agent` helps teams answer questions like:

It is designed to help teams answer questions like:

- Which SKUs are at risk of stockout?
- What should we reorder right now?
- Which items are overstocked or moving abnormally?
- What is the suggested order quantity, reorder point, and service-risk posture per SKU?

## What is included

- Forecasting and safety stock estimation using trailing sales history
- Reorder point, EOQ, days of cover, and stock risk scoring
- Demand anomaly detection
- Recommendation generation with severity-based prioritization
- Agent mode that produces an executive summary plus SKU-specific actions
- REST API, CLI, tests, sample payload, Dockerfile, and zip artifact support

## Project structure

```text
src/inventory_insight_agent/
  agent.py
  api.py
  cli.py
  config.py
  engine.py
  models.py
tests/
examples/
```

## Quick start

### 1. Create a virtual environment

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
```

### 2. Run tests

```bash
pytest
```

### 3. Run the API

```bash
uvicorn inventory_insight_agent.api:app --reload
```

Open [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs).

### 4. Run the CLI

```bash
inventory-insight examples/sample_inventory.json
```

## API usage

### POST `/v1/inventory/insights`

Returns structured metrics and recommendations for each SKU.

### POST `/v1/inventory/agent/run`

Runs the agent wrapper and returns:

- portfolio summary
- prioritized actions
- per-SKU insight cards

Example:

```bash
curl -X POST http://127.0.0.1:8000/v1/inventory/agent/run \
  -H "Content-Type: application/json" \
  -d @examples/sample_inventory.json
```

## Data contract

Each inventory record accepts:

- `sku`
- `product_name`
- `category`
- `on_hand`
- `on_order`
- `reserved`
- `unit_cost`
- `price`
- `lead_time_days`
- `holding_cost_per_unit_per_day`
- `ordering_cost`
- `target_service_level`
- `daily_sales_history`

## Agent behavior

The `InventoryInsightAgent` is deterministic and production-safe. It does not hallucinate actions; it computes them from inventory metrics and returns:

- a concise operational summary
- critical stockout risks
- overstock opportunities
- demand anomalies
- recommended purchase actions

This makes it easy to embed in:

- internal supply chain copilots
- scheduled jobs
- ERP or WMS workflows
- Slack or dashboard alerts

## Cyber Risk Quantification Agent

`cyber-risk-quant-agent` quantifies modeled cyber loss exposure across scenarios and turns the results into risk-treatment actions.

It helps answer questions like:

- Which scenarios create the largest annualized loss expectancy?
- What is the estimated 95% value at risk per scenario?
- Which business units are materially over tolerance?
- Where should we reduce exposure, strengthen controls, or transfer risk first?

What is included:

- FAIR-style deterministic quantification inputs
- annualized loss expectancy and probable loss magnitude
- 95% value at risk estimation
- control-gap and loss exceedance scoring
- scenario-level mitigation recommendations
- agent mode with executive summary and prioritized actions

CLI:

```bash
cyber-risk-quant examples/sample_cyber_risk.json
```

API:

- `POST /v1/cyber-risk/insights`
- `POST /v1/cyber-risk/agent/run`

Example:

```bash
curl -X POST http://127.0.0.1:8000/v1/cyber-risk/agent/run \
  -H "Content-Type: application/json" \
  -d @examples/sample_cyber_risk.json
```

Example integration:

```python
from cyber_risk_quant_agent.agent import CyberRiskQuantAgent
from cyber_risk_quant_agent.models import CyberRiskQuantRequest

payload = CyberRiskQuantRequest.model_validate_json(open("examples/sample_cyber_risk.json").read())
agent = CyberRiskQuantAgent()
response = agent.run(payload)
print(response.summary)
```

## Example integration

```python
from inventory_insight_agent.agent import InventoryInsightAgent
from inventory_insight_agent.models import InventoryInsightRequest

payload = InventoryInsightRequest.model_validate_json(open("examples/sample_inventory.json").read())
agent = InventoryInsightAgent()
response = agent.run(payload)
print(response.summary)
```

## Production notes

- Business logic is isolated from transport layers.
- Validation is enforced with Pydantic models.
- The agent wrapper is deterministic and testable.
- API and CLI both call the same engine.
- The design is ready for extension into background jobs, DB adapters, or LLM-assisted explanation layers.
- The same package layout is used for both inventory and cyber quantification modules.

## Packaging

To create the zip artifact:

```bash
zip -r inventory-insight-agent.zip . -x ".git/*" ".venv/*" "__pycache__/*" ".pytest_cache/*"
```

## Next extensions

- add database adapters for Postgres/Snowflake
- add seasonality-aware forecasting models
- add supplier-specific constraints and MOQ handling
- add event/webhook integrations
- add dashboards or scheduled alerting
