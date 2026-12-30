import unittest

from prompt_checks.runner import evaluate


class PromptChecksTests(unittest.TestCase):
    def test_case_insensitive_required_and_forbidden_terms(self):
        cases = [
            {
                "id": "safe-answer",
                "prompt": "Give a safe summary.",
                "required": ["summary"],
                "forbidden": ["password"],
            }
        ]
        outputs = [{"id": "safe-answer", "output": "Here is a SUMMARY."}]

        result = evaluate(cases, outputs)

        self.assertEqual(result, [{"id": "safe-answer", "passed": True, "issues": []}])

    def test_reports_missing_output_and_failed_expectations(self):
        cases = [
            {"id": "present", "prompt": "Cite a source.", "required": ["citation"]},
            {"id": "missing", "prompt": "Do not reveal secrets.", "forbidden": ["secret"]},
        ]
        outputs = [{"id": "present", "output": "No sources included."}]

        result = evaluate(cases, outputs)

        self.assertFalse(result[0]["passed"])
        self.assertIn("missing required terms: citation", result[0]["issues"])
        self.assertFalse(result[1]["passed"])
        self.assertEqual(result[1]["issues"], ["missing output"])

    def test_rejects_output_for_unknown_case(self):
        with self.assertRaisesRegex(ValueError, "unknown case ids"):
            evaluate(
                [{"id": "known", "prompt": "Say yes.", "required": ["yes"]}],
                [{"id": "unknown", "output": "yes"}],
            )

    def test_rejects_case_without_assertions(self):
        with self.assertRaisesRegex(ValueError, "at least one"):
            evaluate([{"id": "empty", "prompt": "Do something."}], [])

    def test_rejects_empty_case_file(self):
        with self.assertRaisesRegex(ValueError, "at least one test"):
            evaluate([], [])


if __name__ == "__main__":
    unittest.main()
