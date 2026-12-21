import * as path from "path";
import { customLinterCheckTest } from "tests";
import { TrunkLintDriver } from "tests/driver";
import { TEST_DATA } from "tests/utils";

// raivana only runs on MCP client configs, so the input becomes .mcp.json.
const moveToMcpConfig = async (driver: TrunkLintDriver) => {
  driver.moveFile(path.join(TEST_DATA, "basic.in.json"), ".mcp.json");
  await driver.gitDriver?.add(".").commit("moved");
};

customLinterCheckTest({
  linterName: "raivana",
  args: ".mcp.json",
  preCheck: moveToMcpConfig,
});
