#!/usr/bin/env python3
"""Run `betterleaks fs` in detection-only mode and print its JSONL report on stdout.

Trunk YAML cannot append `--config` or `--ignore-file` only when those files exist, so this
wrapper does it. Validation and analysis are forced off, so no credential is sent to a provider.
Betterleaks v2 does not auto-load config or ignore files, so they must be passed explicitly.
"""

import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

CONFIG_PATH = Path(".betterleaks.toml")
IGNORE_PATH = Path(".betterleaksignore")

# Must match success_codes in plugin.yaml. Clean scans exit 0; errors exit with other codes.
LEAKS_FOUND_EXIT_CODE = 101


def build_command(betterleaks: str, targets: list[str], report: Path) -> list[str]:
    command = [
        betterleaks,
        "fs",
        *targets,
        "--validate=false",
        "--analyze=false",
        "--redact",
        "--silent",
        f"--exit-code={LEAKS_FOUND_EXIT_CODE}",
        "--output",
        str(report),
    ]
    if CONFIG_PATH.is_file():
        command += ["--config", str(CONFIG_PATH)]
    if IGNORE_PATH.is_file():
        command += ["--ignore-file", str(IGNORE_PATH)]
    return command


def main(argv: list[str]) -> int:
    targets = argv[1:]
    if not targets:
        print("betterleaks_run.py: no targets given", file=sys.stderr)
        return 2

    betterleaks = shutil.which("betterleaks")
    if betterleaks is None:
        print("betterleaks not found in PATH", file=sys.stderr)
        return 127

    with tempfile.TemporaryDirectory() as tmp:
        report = Path(tmp) / "report.jsonl"
        # A .jsonl output path keeps the report out of stdout, where betterleaks logs would mix in.
        completed = subprocess.run(
            build_command(betterleaks, targets, report), check=False
        )
        if report.exists():
            sys.stdout.write(report.read_text(encoding="utf-8"))
        return completed.returncode


if __name__ == "__main__":
    sys.exit(main(sys.argv))
