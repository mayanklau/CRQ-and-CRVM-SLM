PYTHON ?= python3

.PHONY: install test run zip

install:
	$(PYTHON) -m pip install -e ".[dev]"

test:
	pytest

run:
	uvicorn cyber_risk_vm_agent.api:app --reload

zip:
	zip -r cyber-risk-vm-agent.zip . -x ".git/*" ".venv/*" "__pycache__/*" ".pytest_cache/*"
