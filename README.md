# CRQ Agent

`crq-agent` is a production-grade deterministic cyber risk quantification agent packaged as:

- a reusable Python library
- an API service built with FastAPI
- a CLI for batch analysis
- an agent wrapper that converts raw scenario inputs into prioritized risk-treatment actions

It helps answer questions like:

- Which scenarios create the largest annualized loss expectancy?
- What is the estimated 95% value at risk per scenario?
- Which business units are materially over tolerance?
- Where should we reduce exposure, strengthen controls, or transfer risk first?

## What is included

- FAIR-style deterministic quantification inputs
- annualized loss expectancy and probable loss magnitude
- 95% value at risk estimation
- control-gap and loss exceedance scoring
- scenario-level mitigation recommendations
- agent mode with executive summary and prioritized actions
- REST API, CLI, tests, sample payload, Dockerfile, and zip artifact support

## Project structure

```text
src/cyber_risk_quant_agent/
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
uvicorn cyber_risk_quant_agent.api:app --reload
```

Open [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs).

### 4. Run the CLI

```bash
cyber-risk-quant examples/sample_cyber_risk.json
```

## API usage

- `POST /v1/cyber-risk/insights`
- `POST /v1/cyber-risk/agent/run`

Example:

```bash
curl -X POST http://127.0.0.1:8000/v1/cyber-risk/agent/run \
  -H "Content-Type: application/json" \
  -d @examples/sample_cyber_risk.json
```

## Example integration

```python
from cyber_risk_quant_agent.agent import CyberRiskQuantAgent
from cyber_risk_quant_agent.models import CyberRiskQuantRequest

payload = CyberRiskQuantRequest.model_validate_json(open("examples/sample_cyber_risk.json").read())
agent = CyberRiskQuantAgent()
response = agent.run(payload)
print(response.summary)
```

## Production notes

- Business logic is isolated from transport layers.
- Validation is enforced with Pydantic models.
- The agent wrapper is deterministic and testable.
- API and CLI both call the same engine.
- The design is ready for extension into background jobs, DB adapters, or LLM-assisted explanation layers.

## Packaging

To create the zip artifact:

```bash
zip -r crq-agent.zip . -x ".git/*" ".venv/*" "__pycache__/*" ".pytest_cache/*"
```

## Next extensions

- add control libraries and mapped mitigation catalogs
- add calibrated distributions for Monte Carlo analysis
- add scenario importers for GRC or CMDB systems
- add event/webhook integrations
- add dashboards or scheduled alerting
