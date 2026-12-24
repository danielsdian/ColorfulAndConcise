// ReDoS helper for .github/scripts/validate.py (do not run directly).
// Reads a JSON list of {file, name, pattern, flags} on stdin and asks recheck
// (from the node_modules folder given as the argument) about each one.
//
//   node regex-redos.mjs <node_modules>
//
// Prints the same list, each item with "status" ("safe", "vulnerable" or
// "unknown") and, when known, "type", "degree" and "detail".
import { readFileSync } from "node:fs";
import { createRequire } from "node:module";
import { join, resolve } from "node:path";

const require = createRequire(join(resolve(process.argv[2]), "noop.js"));
const { check } = require("recheck");

const results = [];
for (const item of JSON.parse(readFileSync(0, "utf8"))) {
  // recheck's default random seed is fixed, so the same regex gets the same answer.
  const found = await check(item.pattern, item.flags, { timeout: 20000 });
  results.push({
    ...item,
    status: found.status,
    type: found.complexity?.type,
    degree: found.complexity?.degree,
    detail: found.error?.kind,
  });
}
process.stdout.write(`${JSON.stringify(results)}\n`, () => process.exit(0));
