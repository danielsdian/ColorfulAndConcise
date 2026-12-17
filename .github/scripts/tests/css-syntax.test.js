// Tests for ../css-syntax.js, the CSS syntax helper of validate.py.
// A stand-in css-tree module (on NODE_PATH) makes the results predictable, so
// these tests check the helper's own contract: the tab-separated lines that
// validate.py reads and the exit codes 0, 1 and 2. validate.py's css check
// runs the helper with the real css-tree.
"use strict";

const assert = require("node:assert/strict");
const { spawnSync } = require("node:child_process");
const fs = require("node:fs");
const os = require("node:os");
const path = require("node:path");
const { test } = require("node:test");

const HELPER = path.join(__dirname, "..", "css-syntax.js");

// Reports a parse error at line 3 for "BAD", throws a line-less error for
// "THROW", and accepts anything else.
const FAKE_CSS_TREE = `
exports.parse = (text, options) => {
  if (text.includes("BAD")) options.onParseError({ line: 3, message: "Colon\\n  is expected" });
  if (text.includes("THROW")) throw new Error("parser crashed");
};
`;

function tempDir() {
  return fs.mkdtempSync(path.join(os.tmpdir(), "css-syntax-test-"));
}

function withFakeCssTree() {
  const modules = tempDir();
  fs.mkdirSync(path.join(modules, "css-tree"));
  fs.writeFileSync(path.join(modules, "css-tree", "index.js"), FAKE_CSS_TREE);
  return modules;
}

function css(dir, name, text) {
  const file = path.join(dir, name);
  fs.writeFileSync(file, text);
  return file;
}

function runHelper(files, nodePath) {
  const env = { ...process.env };
  delete env.NODE_PATH;
  if (nodePath !== undefined) env.NODE_PATH = nodePath;
  return spawnSync(process.execPath, [HELPER, ...files], { encoding: "utf8", env });
}

test("valid files print OK and exit 0", () => {
  const dir = tempDir();
  const files = [css(dir, "a.css", "a {}"), css(dir, "b.css", "b {}")];
  const result = runHelper(files, withFakeCssTree());
  assert.equal(result.status, 0);
  assert.equal(result.stdout, `OK\t${files[0]}\nOK\t${files[1]}\n`);
});

test("parse errors print ERROR lines with the line number and exit 1", () => {
  const dir = tempDir();
  const good = css(dir, "good.css", "a {}");
  const bad = css(dir, "bad.css", "a { BAD }");
  const crash = css(dir, "crash.css", "THROW");
  const result = runHelper([good, bad, crash], withFakeCssTree());
  assert.equal(result.status, 1);
  assert.deepEqual(result.stdout.trim().split("\n"), [
    `OK\t${good}`,
    `ERROR\t${bad}\t3\tColon is expected`,
    `ERROR\t${crash}\t\tparser crashed`,
  ]);
});

test("no files is a valid, empty run", () => {
  const result = runHelper([], withFakeCssTree());
  assert.equal(result.status, 0);
  assert.equal(result.stdout, "");
});

test("a missing css-tree exits 2 and names NODE_PATH", () => {
  const empty = tempDir();
  const result = runHelper([], empty);
  assert.equal(result.status, 2);
  assert.ok(result.stderr.includes(`css-tree not found (NODE_PATH=${empty})`), result.stderr);
});

test("without NODE_PATH the message says it is empty", () => {
  const result = runHelper([], undefined);
  assert.equal(result.status, 2);
  assert.match(result.stderr, /css-tree not found \(NODE_PATH=\)/);
});
