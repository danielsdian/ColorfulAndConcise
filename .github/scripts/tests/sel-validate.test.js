// Tests for ../sel-validate.mjs, the SEL helper of validate.py. A stand-in
// engine replaces AIOStreams' StreamSelector; validate.py's sel-engine check
// runs the helper with upstream's real one.
"use strict";

const assert = require("node:assert/strict");
const { spawnSync } = require("node:child_process");
const fs = require("node:fs");
const os = require("node:os");
const path = require("node:path");
const { test } = require("node:test");

const HELPER = path.join(__dirname, "..", "sel-validate.mjs");

function helper(engineSource, expressions) {
  const engine = path.join(fs.mkdtempSync(path.join(os.tmpdir(), "sel-validate-test-")), "engine.mjs");
  fs.writeFileSync(engine, engineSource);
  return spawnSync(process.execPath, [HELPER, engine], { input: JSON.stringify(expressions), encoding: "utf8" });
}

test("prints null or the engine's message for each expression", () => {
  const run = helper(
    `console.log("engine log");
     setInterval(() => {}, 1000); // an open timer must not keep the helper alive
     export const StreamSelector = {
       async testSelect(expression) { if (expression === "bad") throw new Error("unexpected EOF"); },
     };`,
    ["good", "bad"],
  );
  assert.equal(run.status, 0, run.stderr);
  const result = run.stdout.split("\n").find((line) => line.startsWith("SEL-RESULT:"));
  assert.deepEqual(JSON.parse(result.slice("SEL-RESULT:".length)), [null, "unexpected EOF"]);
});

test("exits with 2 when the engine has no tester", () => {
  const run = helper("export const StreamSelector = {};", []);
  assert.equal(run.status, 2);
  assert.match(run.stderr, /testSelect is gone/);
});
