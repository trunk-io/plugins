import * as fs from "fs";
import path from "path";
import { fuzzyLinterCheckTest } from "tests";
import { FileIssue } from "tests/types";
import { TEST_DATA } from "tests/utils";
import { createFuzzyMatcher } from "tests/utils/landing_state";

const vulnExpectedFileIssues = JSON.parse(
  fs.readFileSync(path.resolve(__dirname, "vuln_expected_issues.json")).toString(),
) as FileIssue[];

// grype's findings track its vulnerability database, so the exact set drifts as
// new advisories land (137 here, up from 133 five days earlier). A snapshot of
// them goes stale on its own, so assert an overlap instead, as trivy does. The
// threshold is well under the recorded count but far above zero, which is what
// a regression in path handling would produce.
fuzzyLinterCheckTest({
  linterName: "grype",
  testName: "fs-vuln",
  args: TEST_DATA,
  fileIssueAssertionCallback: createFuzzyMatcher(() => vulnExpectedFileIssues, 50),
});
