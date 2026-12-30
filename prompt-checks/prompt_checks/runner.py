import json
from pathlib import Path


def load_jsonl(path: Path) -> list[dict]:
    records = []
    for line_number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        if not line.strip():
            continue
        try:
            record = json.loads(line)
        except json.JSONDecodeError as error:
            raise ValueError(f"{path}:{line_number}: invalid JSON: {error.msg}") from error
        if not isinstance(record, dict):
            raise ValueError(f"{path}:{line_number}: each line must be a JSON object")
        records.append(record)
    return records


def index_records(records: list[dict], label: str) -> dict[str, dict]:
    indexed = {}
    for record in records:
        record_id = record.get("id")
        if not isinstance(record_id, str) or not record_id:
            raise ValueError(f"{label}: every record needs a non-empty string id")
        if record_id in indexed:
            raise ValueError(f"{label}: duplicate id {record_id!r}")
        indexed[record_id] = record
    return indexed


def evaluate(cases: list[dict], outputs: list[dict]) -> list[dict]:
    if not cases:
        raise ValueError("cases must contain at least one test")
    case_index = index_records(cases, "cases")
    output_index = index_records(outputs, "outputs")
    unknown_ids = sorted(set(output_index) - set(case_index))
    if unknown_ids:
        raise ValueError(f"outputs contain unknown case ids: {', '.join(unknown_ids)}")

    results = []
    for case_id, case in case_index.items():
        if not isinstance(case.get("prompt"), str) or not case["prompt"]:
            raise ValueError(f"case {case_id!r}: prompt must be a non-empty string")
        required = case.get("required", [])
        forbidden = case.get("forbidden", [])
        if not isinstance(required, list) or not all(
            isinstance(term, str) and term for term in required
        ):
            raise ValueError(f"case {case_id!r}: required must be a list of strings")
        if not isinstance(forbidden, list) or not all(
            isinstance(term, str) and term for term in forbidden
        ):
            raise ValueError(f"case {case_id!r}: forbidden must be a list of strings")
        if not required and not forbidden:
            raise ValueError(f"case {case_id!r}: add at least one required or forbidden term")

        output = output_index.get(case_id)
        issues = []
        if output is None:
            issues.append("missing output")
        else:
            text = output.get("output")
            if not isinstance(text, str):
                raise ValueError(f"output {case_id!r}: output must be a string")
            normalized = text.casefold()
            missing = [term for term in required if term.casefold() not in normalized]
            present_forbidden = [
                term for term in forbidden if term.casefold() in normalized
            ]
            if missing:
                issues.append(f"missing required terms: {', '.join(missing)}")
            if present_forbidden:
                issues.append(f"found forbidden terms: {', '.join(present_forbidden)}")

        results.append({"id": case_id, "passed": not issues, "issues": issues})
    return results
