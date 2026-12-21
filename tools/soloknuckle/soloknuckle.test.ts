import { makeToolTestConfig, toolTest } from "tests";

toolTest({
  toolName: "soloknuckle",
  toolVersion: "1.3.6",
  testConfigs: [
    makeToolTestConfig({
      command: ["soloknuckle", "--help"],
      expectedOut: "Usage: soloknuckle",
    }),
  ],
});
