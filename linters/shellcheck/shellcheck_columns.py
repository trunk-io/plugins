#!/usr/bin/env python3
"""Convert shellcheck `-f json1` output into the columns the trunk CLI applies.

shellcheck reports columns in characters (`-f json1` counts a tab as 1).
The trunk CLI's `shellcheck` output parser walks a line in bytes and expands
tabs to 8, so a fix after a multibyte character lands inside that character
and corrupts the file (trunk-io/plugins#1150).
This parser reads `-f json1` on stdin, converts every column to the byte-based,
tab-expanded column trunk expects, and prints the `-f json` array the CLI parses.
"""

import json
import sys

TAB = 8


def trunk_columns(line: str) -> list[int]:
    """Map a 1-based character column to a 1-based trunk column (one past the end included)."""
    cols = [1]
    col = 1
    for ch in line:
        if ch == "\t":
            col += TAB - (col - 1) % TAB
        else:
            col += len(ch.encode("utf-8", errors="surrogateescape"))
        cols.append(col)
    return cols


def main() -> int:
    raw = sys.stdin.read()
    comments = json.loads(raw)["comments"] if raw.strip() else []
    cache: dict[str, list[str]] = {}
    col_cache: dict[tuple[str, int], list[int]] = {}

    def convert(file: str, line: int, column: int) -> int:
        if file not in cache:
            try:
                # newline="" keeps a literal \r inside a line; shellcheck splits on \n only.
                with open(
                    file, encoding="utf-8", errors="surrogateescape", newline=""
                ) as fh:
                    cache[file] = fh.read().split("\n")
            except OSError:
                # Keep shellcheck's columns rather than fail the whole lint run.
                cache[file] = []
        lines = cache[file]
        if not 1 <= line <= len(lines):
            return column
        key = (file, line)
        if key not in col_cache:
            col_cache[key] = trunk_columns(lines[line - 1])
        cols = col_cache[key]
        return cols[min(column, len(cols)) - 1]

    for c in comments:
        f = c["file"]
        c["column"] = convert(f, c["line"], c["column"])
        c["endColumn"] = convert(f, c["endLine"], c["endColumn"])
        for r in (c.get("fix") or {}).get("replacements", []):
            r["column"] = convert(f, r["line"], r["column"])
            r["endColumn"] = convert(f, r["endLine"], r["endColumn"])
    json.dump(comments, sys.stdout)
    return 0


if __name__ == "__main__":
    sys.exit(main())
