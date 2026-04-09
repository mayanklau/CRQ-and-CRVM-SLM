# Cyber Inventory Insight Agent

`cyber-inventory-insight-agent` is a production-grade Python module for assessing enterprise cyber inventory risk across modern form factors:

- IT assets
- OT and industrial assets
- crypto infrastructure and wallets
- cloud, SaaS, identity, IoT, data, and third-party platforms
- custom inventory classes through an extensible form-factor model

The project ships as:

- a reusable Python library
- a FastAPI service
- a CLI for batch analysis
- a deterministic agent wrapper that turns inventory telemetry into executive summaries and prioritized remediation backlogs

## What it does

The agent evaluates inventory risk by combining:

- form-factor-aware exposure modeling
- vulnerability and patch hygiene signals
- control coverage gaps
- operational impact and blast radius
- resilience and recovery posture
- specialized heuristics for OT safety exposure and crypto custody risk

It answers questions like:

- Which assets require immediate containment or remediation?
- Where are the biggest weaknesses across IT, OT, and crypto estates?
- Which form factors are driving aggregate risk?
- What should the remediation backlog look like this quarter?

## Highlights

- deterministic scoring with no black-box dependencies
- first-class support for `it`, `ot`, `crypto`, and custom form factors
- API, CLI, tests, Dockerfile, and sample payload included
- extensible data model for future CMDB, GRC, EDR, CSPM, wallet, or plant-floor integrations
- clean separation between transport, validation, and scoring logic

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
cyber-inventory-insight examples/sample_inventory.json
```

## API usage

- `POST /v1/cyber-inventory/insights`
- `POST /v1/cyber-inventory/agent/run`

Example:

```bash
curl -X POST http://127.0.0.1:8000/v1/cyber-inventory/agent/run \
  -H "Content-Type: application/json" \
  -d @examples/sample_inventory.json
```

## Example integration

```python
from inventory_insight_agent.agent import CyberInventoryInsightAgent
from inventory_insight_agent.models import InventoryInsightRequest

payload = InventoryInsightRequest.model_validate_json(open("examples/sample_inventory.json").read())
agent = CyberInventoryInsightAgent()
response = agent.run(payload)
print(response.summary)
```

## Supported form factors

Built-in form factors:

- `it`
- `ot`
- `crypto`
- `cloud`
- `saas`
- `identity`
- `iot`
- `data`
- `third_party`
- `custom`

Use `custom` together with `custom_form_factor` for any additional asset class, which keeps the model effectively open-ended.

## Packaging

To create the zip artifact:

```bash
zip -r cyber-inventory-insight-agent.zip . -x ".git/*" ".venv/*" "__pycache__/*" ".pytest_cache/*"
```
