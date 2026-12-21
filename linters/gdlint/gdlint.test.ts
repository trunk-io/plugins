import { linterCheckTest } from "tests";
import { TrunkLintDriver } from "tests/driver";

// gdtoolkit >=4.8.0 requires python >=3.11, newer than the default hermetic runtime
const preCheck = (driver: TrunkLintDriver) => {
  const trunkYamlPath = ".trunk/trunk.yaml";
  const currentContents = driver.readFile(trunkYamlPath);
  const newContents = currentContents.replace(/- python@.+\n/, "- python@3.12.2\n");
  driver.writeFile(trunkYamlPath, newContents);
};

// gdlint exits 1 for rule findings and for files it cannot parse alike, so parse_error
// checks that an unparsable file is reported as gdlint/parse-error rather than as clean.
linterCheckTest({ linterName: "gdlint", preCheck });
