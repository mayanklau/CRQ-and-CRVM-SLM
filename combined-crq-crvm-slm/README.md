# Combined CRQ + CRVM Small Language Model

This package is a lightweight local language model that combines domain knowledge from:

- `crq-agent-v2` for FAIR-based cyber risk quantification
- `crvm-agent-v2` for cyber risk and vulnerability management operations

It is intentionally small and self-contained:

- no external model downloads
- no GPU requirement
- pure Python logic over a compact domain corpus
- CLI and FastAPI entry points included

## What it does

- answers CRQ-only questions
- answers CRVM-only questions
- answers combined workflow questions
- generates short n-gram completions for domain prompts

## Run it

```bash
pip install -e ".[dev]"
cyber-fusion-slm ask "How does CRVM feed FAIR quantification?"
uvicorn cyber_fusion_slm.api:app --reload
```

## API

- `GET /health`
- `POST /v1/ask`
- `POST /v1/complete`
