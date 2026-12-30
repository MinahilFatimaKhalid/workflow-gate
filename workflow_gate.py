"""Compare recorded workflow outputs against explicit expectations."""

import argparse
import json
import sys
from pathlib import Path


def load_records(path, value_key):
    records = {}
    for number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        if not line.strip():
            continue
        try:
            row = json.loads(line)
        except ValueError as error:
            raise ValueError(f"{path}:{number}: {error}") from error
        if not isinstance(row, dict) or not isinstance(row.get("case"), str):
            raise ValueError(f"{path}:{number}: expected a string case ID")
        case = row["case"]
        if not case or case in records or not isinstance(row.get(value_key), dict):
            raise ValueError(f"{path}:{number}: invalid or duplicate case: {case!r}")
        records[case] = row[value_key]
    if not records:
        raise ValueError(f"{path}: no cases found")
    return records


def compare(expectations, outputs):
    failures = []
    for case, fields in expectations.items():
        if case not in outputs:
            failures.append({"case": case, "reason": "missing case"})
            continue
        for field, expected in fields.items():
            actual = outputs[case]
            if field not in actual:
                failures.append({"case": case, "field": field, "reason": "missing field"})
            elif json.dumps(expected, sort_keys=True) != json.dumps(actual[field], sort_keys=True):
                failures.append(
                    {"case": case, "field": field, "reason": "changed",
                     "expected": expected, "actual": actual[field]}
                )
    for case in outputs.keys() - expectations.keys():
        failures.append({"case": case, "reason": "unexpected case"})
    return sorted(failures, key=lambda item: (item["case"], item.get("field", "")))


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("expectations", type=Path)
    parser.add_argument("outputs", type=Path)
    args = parser.parse_args(argv)
    try:
        expectations = load_records(args.expectations, "expect")
        outputs = load_records(args.outputs, "output")
    except (OSError, ValueError) as error:
        print(error, file=sys.stderr)
        return 2
    failures = compare(expectations, outputs)
    print(json.dumps({"cases": len(expectations), "failures": failures}, indent=2))
    return int(bool(failures))


if __name__ == "__main__":
    raise SystemExit(main())

