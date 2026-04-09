PYTHON ?= python3

.PHONY: install test run zip

install:
	$(PYTHON) -m pip install -e ".[dev]"

test:
	pytest

run:
	uvicorn inventory_insight_agent.api:app --reload

zip:
	zip -r cyber-inventory-insight-agent.zip . -x ".git/*" ".venv/*" "__pycache__/*" ".pytest_cache/*"
