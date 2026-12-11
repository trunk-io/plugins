import path from "path";
import { customLinterCheckTest } from "tests";
import { TrunkLintDriver } from "tests/driver";
import { TEST_DATA } from "tests/utils";

// gitleaks version 7.0.0 only had an amd64 release asset for darwin, and our runners are x86_64.
const skipTestIf = (version?: string) => version === "7.0.0" && process.platform == "darwin";

customLinterCheckTest({
  linterName: "gitleaks",
  testName: "basic",
  args: path.join(TEST_DATA, "basic.py"),
  skipTestIf,
});

// The repo's .gitleaks.toml must apply. This one allowlists one of the two secrets.
const writeConfig = (driver: TrunkLintDriver) => {
  driver.writeFile(
    ".gitleaks.toml",
    `[extend]
useDefault = true

[allowlist]
regexes = ['''AKIALALEMEL33243OLIA''']
`,
  );
};

customLinterCheckTest({
  linterName: "gitleaks",
  testName: "config",
  args: path.join(TEST_DATA, "basic.py"),
  skipTestIf,
  preCheck: writeConfig,
});
