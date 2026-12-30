import json
import tempfile
import unittest
from pathlib import Path

from context_budget.cli import estimate_tokens, main, scan_paths


class ContextBudgetTests(unittest.TestCase):
    def test_estimate_rounds_up_by_character_count(self):
        self.assertEqual(estimate_tokens(""), 0)
        self.assertEqual(estimate_tokens("abcd"), 1)
        self.assertEqual(estimate_tokens("abcde"), 2)

    def test_directory_scan_skips_hidden_files_and_git_directory(self):
        with tempfile.TemporaryDirectory() as temporary_directory:
            root = Path(temporary_directory)
            (root / "notes.txt").write_text("hello world", encoding="utf-8")
            (root / ".hidden").write_text("ignore", encoding="utf-8")
            (root / ".git").mkdir()
            (root / ".git" / "config").write_text("ignore", encoding="utf-8")

            report = scan_paths([root])

        self.assertEqual(report["totals"]["files"], 1)
        self.assertEqual(report["files"][0]["path"], str(root / "notes.txt"))

    def test_budget_returns_nonzero_when_exceeded(self):
        with tempfile.TemporaryDirectory() as temporary_directory:
            file_path = Path(temporary_directory) / "context.txt"
            file_path.write_text("a" * 20, encoding="utf-8")

            result = main([str(file_path), "--budget", "4", "--json"])

        self.assertEqual(result, 1)

    def test_json_output_is_machine_readable(self):
        with tempfile.TemporaryDirectory() as temporary_directory:
            file_path = Path(temporary_directory) / "context.txt"
            file_path.write_text("abcd", encoding="utf-8")

            from contextlib import redirect_stdout
            from io import StringIO

            output = StringIO()
            with redirect_stdout(output):
                result = main([str(file_path), "--json"])

        self.assertEqual(result, 0)
        self.assertEqual(json.loads(output.getvalue())["totals"]["estimated_tokens"], 1)


if __name__ == "__main__":
    unittest.main()
