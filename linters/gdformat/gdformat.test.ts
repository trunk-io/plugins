import { linterFmtTest } from "tests";
import { TrunkLintDriver } from "tests/driver";

// gdtoolkit >=4.8.0 requires python >=3.11, newer than the default hermetic runtime
const preCheck = (driver: TrunkLintDriver) => {
  const trunkYamlPath = ".trunk/trunk.yaml";
  const currentContents = driver.readFile(trunkYamlPath);
  const newContents = currentContents.replace(/- python@.+\n/, "- python@3.12.2\n");
  driver.writeFile(trunkYamlPath, newContents);
};

linterFmtTest({ linterName: "gdformat", preCheck });
