PYTHON ?= python3

.PHONY: install test run lint zip

install:
	$(PYTHON) -m pip install -e ".[dev]"

test:
	pytest

run:
	uvicorn inventory_insight_agent.api:app --reload

zip:
	zip -r inventory-insight-agent.zip . -x ".git/*" ".venv/*" "__pycache__/*" ".pytest_cache/*"
