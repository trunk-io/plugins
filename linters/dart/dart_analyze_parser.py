#!/usr/bin/env python3
"""Convert `dart analyze --format=json` output to SARIF.

A JSON decoder is used instead of a regex so that escaped characters in paths and
messages (quotes, Windows backslashes) are decoded and no diagnostic is dropped.
"""

import json
import sys

LEVELS = {
    "ERROR": "error",
    "WARNING": "warning",
    "INFO": "note",
}


def to_result(diagnostic):
    start = diagnostic["location"]["range"]["start"]
    return {
        "ruleId": diagnostic["code"],
        "level": LEVELS.get(diagnostic["severity"], "warning"),
        "message": {"text": diagnostic["problemMessage"]},
        "locations": [
            {
                "physicalLocation": {
                    "artifactLocation": {"uri": diagnostic["location"]["file"]},
                    "region": {
                        "startLine": start["line"],
                        "startColumn": start["column"],
                    },
                }
            }
        ],
    }


def main():
    dart_json = json.loads(sys.stdin.read())
    results = [to_result(d) for d in dart_json["diagnostics"]]

    sarif = {
        "$schema": "https://raw.githubusercontent.com/oasis-tcs/sarif-spec/master/Schemata/sarif-schema-2.1.0.json",
        "version": "2.1.0",
        "runs": [{"results": results}],
    }

    print(json.dumps(sarif, indent=2))


if __name__ == "__main__":
    main()
