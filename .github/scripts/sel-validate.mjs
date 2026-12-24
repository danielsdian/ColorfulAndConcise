// SEL helper for .github/scripts/validate.py (do not run directly).
// Loads AIOStreams' own expression engine (upstream's TypeScript source,
// bundled to one ES module by validate.py) and runs each expression through
// StreamSelector.testSelect, the test the app applies when a user saves a
// configuration.
//
//   node sel-validate.mjs <engine.mjs>      (stdin: JSON list of expressions)
//
// Prints one line, "SEL-RESULT:" and a JSON list with null (accepted) or the
// error message of each expression, after anything the engine itself logs.
// Exit code: 0 = tried, 2 = engine unavailable.
import { readFileSync } from "node:fs";
import { resolve } from "node:path";
import { pathToFileURL } from "node:url";

let StreamSelector;
try {
  ({ StreamSelector } = await import(pathToFileURL(resolve(process.argv[2])).href));
  if (typeof StreamSelector?.testSelect !== "function") throw new Error("StreamSelector.testSelect is gone");
} catch (err) {
  console.error(`cannot load the AIOStreams expression engine: ${err.stack || err}`);
  process.exit(2);
}

const results = [];
for (const expression of JSON.parse(readFileSync(0, "utf8"))) {
  try {
    await StreamSelector.testSelect(expression);
    results.push(null);
  } catch (err) {
    results.push(String(err?.message ?? err));
  }
}
// Exit explicitly: the engine leaves timers and handles open.
process.stdout.write(`\nSEL-RESULT:${JSON.stringify(results)}\n`, () => process.exit(0));
