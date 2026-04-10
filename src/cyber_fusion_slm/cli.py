from __future__ import annotations

import argparse
import json

from .model import SmallCyberLanguageModel


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Small local language model for combined CRQ and CRVM knowledge.")
    subparsers = parser.add_subparsers(dest="command", required=True)

    ask_parser = subparsers.add_parser("ask", help="Answer a CRQ, CRVM, or combined question.")
    ask_parser.add_argument("question", help="Question to answer.")

    complete_parser = subparsers.add_parser("complete", help="Generate a lightweight completion.")
    complete_parser.add_argument("prompt", help="Prompt to continue.")
    complete_parser.add_argument("--max-tokens", type=int, default=24)

    return parser


def main() -> None:
    parser = build_parser()
    args = parser.parse_args()
    model = SmallCyberLanguageModel()

    if args.command == "ask":
        print(json.dumps(model.answer(args.question), indent=2))
        return

    if args.command == "complete":
        print(model.complete(args.prompt, max_tokens=args.max_tokens))
        return

    parser.error("Unknown command")
