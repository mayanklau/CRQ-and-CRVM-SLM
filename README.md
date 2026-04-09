# Cyber Risk VM Agent

`cyber-risk-vm-agent` is a production-ready Python package for vulnerability-aware cyber risk analysis across mixed enterprise estates:

- IT, cloud, SaaS, identity, IoT, and data platforms
- OT and industrial control assets
- crypto custody and wallet infrastructure
- custom asset classes through an extensible form-factor model

The project ships as a reusable library, a FastAPI service, and a CLI for batch analysis.

## What makes it production-grade

- deterministic scoring with no LLM dependency in the critical path
- strict request validation, duplicate asset protection, and normalized payload handling
- compatibility shims for the previous `inventory_insight_agent` package name
- health and readiness endpoints for service deployment
- structured response metadata, posture rollups, SLA-oriented backlog actions, and confidence scoring
- Dockerfile, Makefile, sample payload, and automated tests included

## Package layout

```text
src/cyber_risk_vm_agent/
src/inventory_insight_agent/   # compatibility layer
tests/
examples/
```

## Quick start

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
pytest
```

Run the API:

```bash
uvicorn cyber_risk_vm_agent.api:app --reload
```

Run the CLI:

```bash
cyber-risk-vm examples/sample_inventory.json
cyber-risk-vm examples/sample_inventory.json --summary-only
```

## API

- `GET /health`
- `GET /ready`
- `POST /v1/risk/assets:analyze`
- `POST /v1/risk/agent:run`

Legacy aliases are still available:

- `POST /v1/cyber-inventory/insights`
- `POST /v1/cyber-inventory/agent/run`

Example:

```bash
curl -X POST http://127.0.0.1:8000/v1/risk/agent:run \
  -H "Content-Type: application/json" \
  -d @examples/sample_inventory.json
```

## Python usage

```python
from cyber_risk_vm_agent.agent import CyberRiskVulnerabilityAgent
from cyber_risk_vm_agent.models import InventoryInsightRequest

payload = InventoryInsightRequest.model_validate_json(open("examples/sample_inventory.json").read())
response = CyberRiskVulnerabilityAgent().run(payload)
print(response.summary)
```

## Container

```bash
docker build -t cyber-risk-vm-agent .
docker run --rm -p 8000:8000 cyber-risk-vm-agent
```
