import { linterCheckTest, linterFmtTest, TestCallback } from "tests";

// rustfmt succeeds on empty files
linterCheckTest({ linterName: "rustfmt", namedTestPrefixes: ["empty"] });

linterFmtTest({ linterName: "rustfmt", namedTestPrefixes: ["basic"] });

// Only the target is formatted, not the modules it declares.
const childPath = "test_data/child.rs";
const childContents = "pub fn hello( ) { }\n";

const writeChild: TestCallback = (driver) => {
  driver.writeFile(childPath, childContents);
};

const assertChildUnchanged: TestCallback = (driver) => {
  expect(driver.readFile(childPath)).toEqual(childContents);
};

linterFmtTest({
  linterName: "rustfmt",
  namedTestPrefixes: ["module"],
  preCheck: writeChild,
  postCheck: assertChildUnchanged,
});
