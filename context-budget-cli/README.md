# Context Budget CLI

A dependency-free command-line tool that estimates how much local text you plan
to include in an AI assistant's context. It is useful for reviewing project
notes, source files, and prompt attachments before sharing them.

> Token counts are rough estimates (characters divided by four), not the exact
tokenizer used by Claude or any other model. The tool reads files locally and
does not send their contents anywhere.

## Requirements

Python 3.10 or newer. No third-party packages.

## Usage

From the repository root:

```bash
cd context-budget-cli
python -m context_budget README.md src/
python -m context_budget docs/ --budget 12000
python -m context_budget prompt.txt --json
```

Directories are scanned recursively. Hidden paths and common generated
directories (`.git`, `.venv`, `node_modules`, and `__pycache__`) are skipped.
Pass a hidden file directly if you want to inspect it.

Exit codes: `0` when the scan succeeds and is within budget, `1` when the
estimate exceeds `--budget`, and `2` for invalid paths or unreadable files.
The JSON output includes per-file counts, totals, and budget status.

## Tests

From the repository root:

```bash
cd context-budget-cli
python -m unittest discover -s tests -v
```

## License

MIT
