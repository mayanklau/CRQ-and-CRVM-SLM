PYTHON ?= python3

.PHONY: install test run lint zip

install:
	$(PYTHON) -m pip install -e ".[dev]"

test:
	pytest

run:
	uvicorn cyber_risk_quant_agent.api:app --reload

zip:
	zip -r crq-agent.zip . -x ".git/*" ".venv/*" "__pycache__/*" ".pytest_cache/*"
