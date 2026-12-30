import argparse
import json
import sys
from pathlib import Path

from .runner import evaluate, load_jsonl


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Check saved prompt outputs against deterministic JSONL cases."
    )
    parser.add_argument("cases", type=Path, help="JSONL test cases")
    parser.add_argument("outputs", type=Path, help="JSONL candidate outputs")
    parser.add_argument("--json", action="store_true", help="print JSON instead")
    args = parser.parse_args(argv)

    try:
        results = evaluate(load_jsonl(args.cases), load_jsonl(args.outputs))
    except (OSError, UnicodeError, ValueError) as error:
        print(f"prompt-checks: {error}", file=sys.stderr)
        return 2

    passed = sum(result["passed"] for result in results)
    summary = {"passed": passed, "failed": len(results) - passed, "results": results}
    if args.json:
        print(json.dumps(summary, indent=2))
    else:
        for result in results:
            status = "PASS" if result["passed"] else "FAIL"
            detail = f' — {"; ".join(result["issues"])}' if result["issues"] else ""
            print(f'{status} {result["id"]}{detail}')
        print(f"Summary: {passed} passed, {len(results) - passed} failed")

    return 0 if passed == len(results) else 1
