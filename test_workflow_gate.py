import contextlib
import io
import tempfile
import unittest
from pathlib import Path

from workflow_gate import compare, load_records, main


class WorkflowGateTests(unittest.TestCase):
    def test_passing_fixture_and_regression(self):
        with contextlib.redirect_stdout(io.StringIO()) as report:
            self.assertEqual(main(["examples/expectations.jsonl", "examples/passing.jsonl"]), 0)
            self.assertEqual(main(["examples/expectations.jsonl", "examples/regression.jsonl"]), 1)
        self.assertIn("approval_required", report.getvalue())

    def test_missing_and_unexpected_cases(self):
        self.assertEqual(compare({"expected": {}}, {"extra": {}}), [
            {"case": "expected", "reason": "missing case"},
            {"case": "extra", "reason": "unexpected case"},
        ])

    def test_distinguishes_missing_null_and_boolean_values(self):
        result = compare({"case": {"missing": None, "flag": True}}, {"case": {"flag": 1}})
        self.assertEqual([failure["reason"] for failure in result], ["changed", "missing field"])

    def test_duplicate_records_are_invalid(self):
        with tempfile.TemporaryDirectory() as directory:
            fixture = Path(directory) / "duplicate.jsonl"
            fixture.write_text('{"case":"a","output":{}}\n' * 2, encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "duplicate"):
                load_records(fixture, "output")


if __name__ == "__main__":
    unittest.main()

