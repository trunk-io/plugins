# Betterleaks

Runs [Betterleaks](https://github.com/betterleaks/betterleaks) v2 (`betterleaks fs`) to find secrets
in files. It is the maintained successor to [gitleaks](../gitleaks/), which is feature complete and
only receives security patches.

- Detection only. Credential validation and analysis are forced off, so no secret is sent to a
  provider. Do not add `-v` or `-a` to a Trunk config.
- Findings are reported as SARIF errors with the rule ID and file location. Matched values are never
  printed.
- Config and ignore files are not auto-loaded by Betterleaks v2. This linter passes them explicitly:
  - `.betterleaks.toml`: custom rules and filters
    (`betterleaks config check --config .betterleaks.toml` validates it)
  - `.betterleaksignore`: value fingerprints to ignore. Create entries with
    `printf '%s' "$SECRET" | betterleaks fingerprint >> .betterleaksignore`

## Migrating from gitleaks

Betterleaks v2 is not a drop-in replacement for gitleaks configs:

- `.gitleaks.toml` is not read. Rename it to `.betterleaks.toml` only after it passes
  `betterleaks config check`.
- `allowlist` / `allowlists` are rejected. Convert them to `prefilter` or `filter` expressions. See
  the
  [v2 migration guide](https://github.com/betterleaks/betterleaks/blob/v2.0.3/docs/v2_migration.md).
- `.gitleaksignore` entries are `file:rule:line` locations. Betterleaks ignores use secret value
  fingerprints, so regenerate them.

## Usage

```bash
trunk check enable betterleaks
trunk check --filter=betterleaks
```

The wrapper lives in [betterleaks_run.py](betterleaks_run.py) and the SARIF conversion in
[betterleaks_to_sarif.py](betterleaks_to_sarif.py).
