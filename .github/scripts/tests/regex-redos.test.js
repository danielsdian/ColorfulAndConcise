// Tests for ../regex-redos.mjs, the ReDoS helper of validate.py. A stand-in
// "recheck" package makes the answers predictable and needs no install.
"use strict";

const assert = require("node:assert/strict");
const { spawnSync } = require("node:child_process");
const fs = require("node:fs");
const os = require("node:os");
const path = require("node:path");
const { test } = require("node:test");

const HELPER = path.join(__dirname, "..", "regex-redos.mjs");

const FAKE_RECHECK = `
exports.check = async (source, flags) =>
  source === "bad"
    ? { status: "vulnerable", complexity: { type: "polynomial", degree: 3 } }
    : source === "odd"
      ? { status: "unknown", error: { kind: "timeout" } }
      : { status: "safe", flags };
`;

test("asks recheck about every regex and prints what it answers", () => {
  // The helper resolves "recheck" from the node_modules folder it is given.
  const temp = fs.mkdtempSync(path.join(os.tmpdir(), "regex-redos-test-"));
  const nodeModules = path.join(temp, "node_modules");
  fs.mkdirSync(path.join(nodeModules, "recheck"), { recursive: true });
  fs.writeFileSync(path.join(nodeModules, "recheck", "index.js"), FAKE_RECHECK);
  const input = ["bad", "odd", "fine"].map((pattern) => ({ name: pattern, pattern, flags: "i" }));

  const run = spawnSync(process.execPath, [HELPER, nodeModules], { input: JSON.stringify(input), encoding: "utf8" });

  assert.equal(run.status, 0, run.stderr);
  const [bad, odd, fine] = JSON.parse(run.stdout);
  assert.deepEqual([bad.status, bad.type, bad.degree, bad.name], ["vulnerable", "polynomial", 3, "bad"]);
  assert.deepEqual([odd.status, odd.detail], ["unknown", "timeout"]);
  assert.equal(fine.status, "safe");
});
