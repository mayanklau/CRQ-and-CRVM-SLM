from __future__ import annotations

import argparse
import json
from pathlib import Path

from .agent import InventoryInsightAgent
from .models import InventoryInsightRequest


def main() -> None:
    parser = argparse.ArgumentParser(description="Run the Inventory Insight Agent on a JSON payload.")
    parser.add_argument("input_file", type=Path, help="Path to a JSON payload matching InventoryInsightRequest")
    args = parser.parse_args()

    payload = InventoryInsightRequest.model_validate_json(args.input_file.read_text())
    response = InventoryInsightAgent().run(payload)
    print(json.dumps(response.model_dump(), indent=2))


if __name__ == "__main__":
    main()
