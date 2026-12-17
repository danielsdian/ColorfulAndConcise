// Tests for ../formatter-render.mjs, the render helper of validate.py.
// A small stand-in for AIOStreams' formatter engine (same exports, a much
// simpler template language) makes the output predictable, so these tests
// check the helper's own work: building each case's context from the field
// registry, the hooks it hands the engine, the app's line post-processing,
// the JSON it prints and its exit codes. validate.py's render check runs the
// helper with upstream's real engine.
"use strict";

const assert = require("node:assert/strict");
const { spawnSync } = require("node:child_process");
const fs = require("node:fs");
const os = require("node:os");
const path = require("node:path");
const { test } = require("node:test");

const HELPER = path.join(__dirname, "..", "formatter-render.mjs");

// Template language of the stand-in engine:
//   {stream.resolution}  one value, via hooks.resolveVariable ("-" when unset)
//   {values:stream.tags} a list, via hooks.resolveValues, joined with ","
//   DEEP                 reports a nesting error through hooks.onDepthExceeded
//   WARN                 makes validateTemplate return two diagnostics
const FAKE_ENGINE = `
export const REMOVE_LINE_SENTINEL = "<rm>";
export const NEW_LINE_SENTINEL = "<nl>";
export const comparatorFunctions = { eq: (a, b) => a === b };
export const FIELD_REGISTRY = {
  stream: ["resolution", "tags", "audioTracks", "subtitleTracks"],
  track: ["lang", "title"],
  service: ["shortName"],
  metadata: ["title"],
  addon: ["name"],
  user: [],
};
export function canonicaliseField(section, property) {
  if (section === "alias") return ["stream", "resolution"];
  return (FIELD_REGISTRY[section] ?? []).includes(property) ? [section, property] : null;
}
export function validateTemplate(template) {
  return template.includes("WARN") ? [{ message: "unknown function" }, "plain diagnostic"] : [];
}
export function compileTemplate(template, hooks) {
  if (template.includes("DEEP")) hooks.onDepthExceeded(10);
  return (values) => template
    .replace(/\\{values:([a-z.]+)\\}/gi, (_, source) => (hooks.resolveValues(source, values) ?? ["-"]).join(","))
    .replace(/\\{([a-z]+\\.[a-z]+)\\}/gi, (_, source) => hooks.resolveVariable(source, values) ?? "-")
    .replace("{tracks}", () => values.stream.audioTracks.map((t) => t.lang + "/" + t.title).join(","));
}
`;

function tempDir() {
  return fs.mkdtempSync(path.join(os.tmpdir(), "formatter-render-test-"));
}

function writeJson(dir, name, data) {
  const file = path.join(dir, name);
  fs.writeFileSync(file, JSON.stringify(data));
  return file;
}

function render(engineSource, formatters, cases) {
  const dir = tempDir();
  const engine = path.join(dir, "engine.mjs");
  fs.writeFileSync(engine, engineSource);
  const casesFile = writeJson(dir, "cases.json", { cases });
  const files = Object.entries(formatters).map(([name, templates]) => writeJson(dir, name, templates));
  const result = spawnSync(process.execPath, [HELPER, engine, casesFile, ...files], { encoding: "utf8" });
  return { ...result, files };
}

const CASES = [
  {
    label: "full",
    fields: {
      stream: { resolution: "2160p", tags: ["HDR", 7, "DV"], audioTracks: [{ lang: "pt" }] },
      service: { shortName: "RD" },
    },
  },
  { label: "empty" },
];

test("renders each case with each formatter the way the app shows it", () => {
  const formatters = {
    "en.json": {
      name: "{service.shortName} {stream.resolution}   ",
      description: [
        "{stream.resolution}<nl>{values:stream.tags}",
        "",
        "   ",
        "hidden<rm>",
        "{stream.missing} {alias.anything} {values:service.shortName} {values:stream.missing}",
        "{track.lang} {tracks}",
      ].join("\n"),
    },
    "pt.json": { name: "WARN DEEP" },
  };
  const result = render(FAKE_ENGINE, formatters, CASES);
  assert.equal(result.status, 0, result.stderr);
  const [en, pt] = result.files;
  const output = JSON.parse(result.stdout);

  assert.deepEqual(output.diagnostics[en], { name: [], description: [], _depth: [] });
  assert.deepEqual(output.diagnostics[pt], {
    name: ["unknown function", "plain diagnostic"],
    _depth: ["template nesting exceeds the engine limit of 10"],
  });

  assert.deepEqual(output.renders[en].full, {
    name: ["RD 2160p"],
    description: ["2160p", "HDR,DV", "- 2160p RD -", "- pt/null"],
  });
  // Every registered field starts as null, as in a real stream without it.
  assert.deepEqual(output.renders[en].empty, {
    name: ["- -"],
    description: ["-", "-", "- - - -", "-"],
  });
  assert.deepEqual(output.renders[pt].full, { name: ["WARN DEEP"] });
});

test("depth errors belong to the formatter that caused them", () => {
  const result = render(FAKE_ENGINE, { "a.json": { name: "DEEP" }, "b.json": { name: "x" } }, []);
  assert.equal(result.status, 0, result.stderr);
  const output = JSON.parse(result.stdout);
  assert.equal(output.diagnostics[result.files[0]]._depth.length, 1);
  assert.deepEqual(output.diagnostics[result.files[1]]._depth, []);
  assert.deepEqual(output.renders[result.files[0]], {});
});

test("an engine that cannot be loaded exits 2", () => {
  const result = render("throw new Error('broken bundle');", {}, []);
  assert.equal(result.status, 2);
  assert.match(result.stderr, /cannot load the AIOStreams formatter engine from .*engine\.mjs: Error: broken bundle/);
});

test("an engine that throws a non-error value still explains itself", () => {
  const result = render("throw 'not an Error';", {}, []);
  assert.equal(result.status, 2);
  assert.match(result.stderr, /engine\.mjs: not an Error/);
});
