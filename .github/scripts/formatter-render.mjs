// Formatter render helper for .github/scripts/validate.py (do not run directly).
// Loads AIOStreams' own formatter engine (upstream's TypeScript source, bundled
// to one ES module by validate.py) and renders each case of a cases file with each formatter, the way the app
// does: blank lines and {tools.removeLine} lines dropped, {tools.newLine} split.
//
//   node formatter-render.mjs <engine.mjs> <cases.json> <formatter.json>...
//
// Prints one JSON object: {"diagnostics": {file: {template: [...]}},
// "renders": {file: {case: {"name": [...], "description": [...]}}}}.
// Exit code: 0 = rendered, 2 = engine unavailable.
import { readFileSync } from "node:fs";
import { resolve } from "node:path";
import { pathToFileURL } from "node:url";

const [enginePath, casesPath, ...formatters] = process.argv.slice(2);
let engine;
try {
  engine = await import(pathToFileURL(resolve(enginePath)).href);
} catch (err) {
  console.error(`cannot load the AIOStreams formatter engine from ${enginePath}: ${err.stack || err}`);
  process.exit(2);
}
const {
  canonicaliseField, comparatorFunctions, compileTemplate, FIELD_REGISTRY,
  NEW_LINE_SENTINEL, REMOVE_LINE_SENTINEL, validateTemplate,
} = engine;

const readField = (source, values) => {
  const [section, property] = source.trim().split(".");
  const canonical = canonicaliseField(section, property);
  return canonical ? values[canonical[0]]?.[canonical[1]] : undefined;
};
const depthErrors = [];
const hooks = {
  comparators: comparatorFunctions,
  resolveVariable(source, values) {
    const value = readField(source, values);
    return value == null ? undefined : String(value);
  },
  resolveValues(source, values) {
    const value = readField(source, values);
    if (value == null) return undefined;
    return Array.isArray(value) ? value.filter((item) => typeof item === "string") : [String(value)];
  },
  onDepthExceeded(depth) {
    depthErrors.push(`template nesting exceeds the engine limit of ${depth}`);
  },
};

// Every field the engine knows starts as null, as in a real stream without it.
const blank = (section) => Object.fromEntries((FIELD_REGISTRY[section] ?? []).map((key) => [key, null]));
const context = (fields = {}) => {
  const stream = { ...blank("stream"), ...fields.stream };
  for (const key of ["audioTracks", "subtitleTracks"]) {
    stream[key] = (stream[key] ?? []).map((track) => ({ ...blank("track"), ...track }));
  }
  const out = { stream };
  for (const section of ["metadata", "service", "addon", "user", "config"]) {
    out[section] = { ...blank(section), ...fields[section] };
  }
  return out;
};
// What the app shows: AIOStreams' formatters/base.ts post-processing.
const lines = (text) =>
  text
    .split("\n")
    .filter((line) => line.trim() !== "" && !line.includes(REMOVE_LINE_SENTINEL))
    .join("\n")
    .replaceAll(NEW_LINE_SENTINEL, "\n")
    .split("\n")
    .map((line) => line.trimEnd());

const cases = JSON.parse(readFileSync(casesPath, "utf8")).cases;
const result = { diagnostics: {}, renders: {} };
for (const file of formatters) {
  const templates = JSON.parse(readFileSync(file, "utf8"));
  result.diagnostics[file] = {};
  const compiled = {};
  for (const [key, template] of Object.entries(templates)) {
    result.diagnostics[file][key] = validateTemplate(template).map((d) => d.message ?? String(d));
    compiled[key] = compileTemplate(template, hooks);
  }
  result.diagnostics[file]._depth = depthErrors.splice(0);
  result.renders[file] = {};
  for (const item of cases) {
    const rendered = {};
    for (const [key, render] of Object.entries(compiled)) {
      rendered[key] = lines(render(context(item.fields)));
    }
    result.renders[file][item.label] = rendered;
  }
}
console.log(JSON.stringify(result));
