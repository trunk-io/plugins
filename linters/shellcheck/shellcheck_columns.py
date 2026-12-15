#!/usr/bin/env python3
"""Convert shellcheck `-f json1` output into the columns the trunk CLI applies.

shellcheck reports columns in characters (`-f json1` counts a tab as 1).
The trunk CLI's `shellcheck` output parser walks a line in bytes and expands
tabs to 8, so a fix after a multibyte character lands inside that character
and corrupts the file (trunk-io/plugins#1150).
This parser reads `-f json1` on stdin, converts every column to the byte-based,
tab-expanded column trunk expects, and prints the `-f json` array the CLI parses.
"""

from __future__ import annotations  # `int | None` must not be evaluated on Python 3.9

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

    def convert(file: str, line: int, column: int) -> int | None:
        """Return the trunk column, or None when the source line cannot be read."""
        if file not in cache:
            try:
                # newline="" keeps a literal \r inside a line; shellcheck splits on \n only.
                with open(
                    file, encoding="utf-8", errors="surrogateescape", newline=""
                ) as fh:
                    cache[file] = fh.read().split("\n")
            except OSError:
                cache[file] = []
        lines = cache[file]
        if not 1 <= line <= len(lines):
            return None
        key = (file, line)
        if key not in col_cache:
            col_cache[key] = trunk_columns(lines[line - 1])
        cols = col_cache[key]
        return cols[min(column, len(cols)) - 1]

    for c in comments:
        f = c["file"]
        # The issue location is only displayed, so keep shellcheck's value if it cannot be converted.
        c["column"] = convert(f, c["line"], c["column"]) or c["column"]
        c["endColumn"] = convert(f, c["endLine"], c["endColumn"]) or c["endColumn"]
        fix = c.get("fix")
        if not fix:
            continue
        for r in fix.get("replacements", []):
            start = convert(f, r["line"], r["column"])
            end = convert(f, r["endLine"], r["endColumn"])
            if start is None or end is None:
                # An unconverted json1 column would edit the wrong bytes; drop the autofix.
                c["fix"] = None  # shellcheck's own value for "no autofix"
                break
            r["column"], r["endColumn"] = start, end
    json.dump(comments, sys.stdout)
    return 0


if __name__ == "__main__":
    sys.exit(main())
