"""Command-line interface for FlowSleuth."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from .baseline import diagnose as baseline_diagnose
from .evaluation import evaluate


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="flowsleuth")
    subparsers = parser.add_subparsers(dest="command", required=True)

    diagnose = subparsers.add_parser("baseline", help="Run the deterministic baseline on one case")
    diagnose.add_argument("case_dir", type=Path)

    evaluate_baseline = subparsers.add_parser(
        "evaluate-baseline", help="Evaluate the baseline on the fixed benchmark"
    )
    evaluate_baseline.add_argument(
        "--benchmark", type=Path, default=Path("evaluation/benchmark")
    )
    evaluate_baseline.add_argument("--output", type=Path)
    return parser


def main() -> int:
    args = _parser().parse_args()
    if args.command == "baseline":
        result = baseline_diagnose(args.case_dir)
    else:
        result = evaluate(args.benchmark, baseline_diagnose)
        if args.output:
            args.output.parent.mkdir(parents=True, exist_ok=True)
            args.output.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

