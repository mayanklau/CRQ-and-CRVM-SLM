from __future__ import annotations

import argparse
import json
from pathlib import Path

from .agent import CyberRiskQuantAgent
from .models import CyberRiskQuantRequest


def main() -> None:
    parser = argparse.ArgumentParser(description="Run the Cyber Risk Quantification Agent on a JSON payload.")
    parser.add_argument("input_file", type=Path, help="Path to a JSON payload matching CyberRiskQuantRequest")
    args = parser.parse_args()

    payload = CyberRiskQuantRequest.model_validate_json(args.input_file.read_text())
    response = CyberRiskQuantAgent().run(payload)
    print(json.dumps(response.model_dump(), indent=2))


if __name__ == "__main__":
    main()
