# Prompt Checks

A dependency-free test runner for checking saved AI-assistant outputs against
simple, explicit expectations. Use it to catch prompt regressions in reusable
examples or workflows without making API calls or requiring an API key.

This tool checks literal required and forbidden phrases. It does **not** call
Claude, judge meaning, or replace human review. Generate candidate answers
separately, save them as JSONL, and run the checks locally.

## Requirements

Python 3.10 or newer. No third-party packages.

## Format

Create `cases.jsonl`, one JSON object per line:

```json
{"id":"summary-has-caveat","prompt":"Summarize the report and state important caveats.","required":["caveat"],"forbidden":["guaranteed"]}
{"id":"answer-is-clear","prompt":"Explain the result in plain language.","required":["because"]}
```

Save candidate answers in `outputs.jsonl` with matching IDs:

```json
{"id":"summary-has-caveat","output":"The report indicates a trend, but there is an important caveat."}
{"id":"answer-is-clear","output":"This happened because the input changed."}
```

## Run

From the repository root:

```bash
cd prompt-checks
python -m prompt_checks cases.jsonl outputs.jsonl
python -m prompt_checks cases.jsonl outputs.jsonl --json
```

Matching is case-insensitive. Every case needs at least one `required` or
`forbidden` phrase. Missing outputs fail; unknown output IDs and malformed
records are reported as input errors.

Exit codes: `0` when all cases pass, `1` when one or more fail, and `2` for
invalid input files.

## Tests

From the repository root:

```bash
cd prompt-checks
python -m unittest discover -s tests -v
```

## License

MIT
