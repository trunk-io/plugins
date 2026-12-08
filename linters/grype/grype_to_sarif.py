#!/usr/bin/env python3
"""Rewrite grype's SARIF so result paths are relative to the workspace.

grype emits an artifactLocation uri of "/<basename>" (e.g. "/Gemfile.lock"),
which trunk resolves as an absolute path outside the workspace, so every
finding is dropped. The scanned path is still recoverable: grype records it in
logicalLocations[0].fullyQualifiedName as "<path>://<basename>". This takes the
left-hand side of that and uses it as the uri.
"""

import json
import sys


def workspace_path(location):
    """The scanned path for a SARIF location, or None if grype did not record one."""
    for logical in location.get("logicalLocations", []):
        fqn = logical.get("fullyQualifiedName", "")
        path, separator, _ = fqn.partition("://")
        if separator and path:
            return path

    return None


def main():
    raw = sys.stdin.read()
    if not raw.strip():
        sys.exit("grype produced no output; expected SARIF on stdout")

    try:
        sarif = json.loads(raw)
    except json.JSONDecodeError as err:
        sys.exit(f"could not parse grype output as JSON: {err}")

    for run in sarif.get("runs", []):
        for result in run.get("results", []):
            for location in result.get("locations", []):
                path = workspace_path(location)
                if path is None:
                    continue

                artifact = location.get("physicalLocation", {}).get("artifactLocation")
                if artifact is not None:
                    artifact["uri"] = path

    print(json.dumps(sarif, indent=2))


if __name__ == "__main__":
    main()
