import argparse
import json
import math
import sys
from pathlib import Path

IGNORED_DIRECTORIES = {".git", ".venv", "node_modules", "__pycache__"}


def estimate_tokens(text: str) -> int:
    """Return a rough estimate; actual tokenization depends on the model."""
    return math.ceil(len(text) / 4)


def find_files(paths: list[Path]) -> list[Path]:
    files: dict[Path, Path] = {}
    for path in paths:
        if not path.exists():
            raise FileNotFoundError(f"Path does not exist: {path}")
        if path.is_file():
            files[path] = path
            continue
        if not path.is_dir():
            raise ValueError(f"Not a file or directory: {path}")
        for candidate in path.rglob("*"):
            relative = candidate.relative_to(path)
            if any(
                part.startswith(".") or part in IGNORED_DIRECTORIES
                for part in relative.parts
            ):
                continue
            if candidate.is_file():
                files[candidate] = candidate
    return sorted(files.values(), key=lambda item: str(item))


def scan_paths(paths: list[Path]) -> dict:
    records = []
    for path in find_files(paths):
        text = path.read_text(encoding="utf-8")
        records.append(
            {
                "path": str(path),
                "characters": len(text),
                "words": len(text.split()),
                "estimated_tokens": estimate_tokens(text),
            }
        )
    return {
        "files": records,
        "totals": {
            "files": len(records),
            "characters": sum(item["characters"] for item in records),
            "words": sum(item["words"] for item in records),
            "estimated_tokens": sum(item["estimated_tokens"] for item in records),
        },
    }


def positive_int(value: str) -> int:
    try:
        number = int(value)
    except ValueError as error:
        raise argparse.ArgumentTypeError("must be a positive integer") from error
    if number < 1:
        raise argparse.ArgumentTypeError("must be a positive integer")
    return number


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Estimate the size of files you plan to include as AI context."
    )
    parser.add_argument("paths", nargs="+", type=Path, help="files or directories")
    parser.add_argument(
        "--budget",
        type=positive_int,
        help="token estimate limit; exit with status 1 when exceeded",
    )
    parser.add_argument("--json", action="store_true", help="print JSON instead")
    args = parser.parse_args(argv)

    try:
        report = scan_paths(args.paths)
    except (OSError, UnicodeError, ValueError) as error:
        print(f"context-budget: {error}", file=sys.stderr)
        return 2

    within_budget = (
        args.budget is None
        or report["totals"]["estimated_tokens"] <= args.budget
    )
    report["budget"] = args.budget
    report["within_budget"] = within_budget

    if args.json:
        print(json.dumps(report, indent=2))
    else:
        for item in report["files"]:
            print(
                f'{item["path"]}: {item["estimated_tokens"]} estimated tokens '
                f'({item["words"]} words, {item["characters"]} characters)'
            )
        total = report["totals"]
        print(
            f'Total: {total["estimated_tokens"]} estimated tokens across '
            f'{total["files"]} file(s)'
        )
        if args.budget is not None:
            status = "within" if within_budget else "over"
            print(f"Budget: {args.budget} ({status} budget)")

    return 0 if within_budget else 1
