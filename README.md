# Workflow Regression Tests

Catch changes in recorded AI and automation outputs before deployment. The CLI compares structured results against explicit expectations and emits a JSON report for CI. It runs locally with Python 3.11 or later and needs no API key or third-party dependencies.

## Quickstart

```sh
python workflow_gate.py examples/expectations.jsonl examples/passing.jsonl
python workflow_gate.py examples/expectations.jsonl examples/regression.jsonl
python -m unittest -v
```

The first command passes. The second reports that a synthetic billing workflow skipped a required human approval. Exit codes are 0 for a match, 1 for a regression, and 2 for invalid input.

## Use your own records

Both files use JSON Lines. Match rows by their unique string `case` IDs. In the expectations file, put fields to compare under `expect`. In the candidate file, put recorded fields under `output`. Additional output fields are allowed. Nested values are checked as complete JSON values, and array order matters. A missing or unexpected case fails the check.

Export sanitized records from your workflow before running the gate. Reports include expected and observed values, so use synthetic data in public CI. This release checks recorded outputs. It does not execute workflows or assess the factual accuracy of free-text responses.

## Contribute

Open an issue with a minimal synthetic example and the behavior you expect. Run the test suite from the repository root when proposing a change.


