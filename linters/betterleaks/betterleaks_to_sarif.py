#!/usr/bin/env python3
"""Convert Betterleaks v2 JSONL findings (stdin) into SARIF (stdout).

Only the rule ID, description, and file location are reported. Matched values are never copied
into SARIF output.
"""

import json
import sys
from collections.abc import Iterable

SARIF_SCHEMA = "https://raw.githubusercontent.com/oasis-tcs/sarif-spec/master/Schemata/sarif-schema-2.1.0.json"


def to_result_sarif(finding: dict) -> dict:
    location = finding.get("location", {})
    rule_id = finding["rule_id"]
    path = location.get("path", "")
    return {
        "ruleId": rule_id,
        "level": "error",
        "message": {"text": f"{rule_id} has detected secret for file {path}."},
        "locations": [
            {
                "physicalLocation": {
                    "artifactLocation": {"uri": path},
                    "region": {
                        "startLine": location.get("start_line", 1),
                        "startColumn": location.get("start_column", 1),
                    },
                }
            }
        ],
    }


def parse_records(lines: Iterable[str]) -> tuple[list[dict], dict | None]:
    findings: list[dict] = []
    scan: dict | None = None
    for line in lines:
        if not line.strip():
            continue
        record = json.loads(line)
        if "finding" in record:
            findings.append(record["finding"])
        elif "scan" in record:
            scan = record["scan"]
    return findings, scan


def main() -> int:
    findings, scan = parse_records(sys.stdin)
    if scan is None:
        print(
            "betterleaks_to_sarif.py: no scan record in report; refusing to report",
            file=sys.stderr,
        )
        return 2
    if scan.get("state") != "complete":
        print(
            f"betterleaks_to_sarif.py: scan state is {scan.get('state')}; refusing partial results",
            file=sys.stderr,
        )
        return 2

    sarif = {
        "$schema": SARIF_SCHEMA,
        "version": "2.1.0",
        "runs": [
            {
                "tool": {"driver": {"name": "betterleaks"}},
                "results": [to_result_sarif(finding) for finding in findings],
            }
        ],
    }
    print(json.dumps(sarif, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
