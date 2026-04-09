from __future__ import annotations

import argparse
import json
from pathlib import Path

from .agent import CyberRiskVulnerabilityAgent
from .models import InventoryInsightRequest


def main() -> None:
    parser = argparse.ArgumentParser(description="Run the Cyber Risk VM Agent on a JSON payload.")
    parser.add_argument("input_file", type=Path, help="Path to a JSON payload matching InventoryInsightRequest")
    parser.add_argument("--summary-only", action="store_true", help="Print only the executive summary")
    parser.add_argument("--compact", action="store_true", help="Emit compact JSON instead of pretty JSON")
    args = parser.parse_args()

    payload = InventoryInsightRequest.model_validate_json(args.input_file.read_text())
    response = CyberRiskVulnerabilityAgent().run(payload)
    if args.summary_only:
        print(response.summary)
        return
    indent = None if args.compact else 2
    print(json.dumps(response.model_dump(), indent=indent))


if __name__ == "__main__":
    main()
