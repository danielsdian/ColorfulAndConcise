// CSS syntax helper for .github/scripts/validate.py (do not run directly).
// Parses each file with css-tree and prints one tab-separated line per file:
//   OK<TAB>file            or   ERROR<TAB>file<TAB>line<TAB>message
// Exit code: 0 = all valid, 1 = syntax errors, 2 = css-tree unavailable.
"use strict";

const fs = require("fs");

let csstree;
try {
  csstree = require("css-tree");
} catch (err) {
  console.error(`css-tree not found (NODE_PATH=${process.env.NODE_PATH || ""}): ${err.message}`);
  process.exit(2);
}

let errors = 0;
for (const file of process.argv.slice(2)) {
  const failures = [];
  try {
    csstree.parse(fs.readFileSync(file, "utf8"), {
      filename: file,
      positions: true,
      onParseError(err) {
        failures.push(err);
      }
    });
  } catch (err) {
    failures.push(err);
  }
  if (failures.length === 0) {
    console.log(`OK\t${file}`);
    continue;
  }
  for (const err of failures) {
    errors++;
    const message = String(err.message).replace(/\s+/g, " ");
    console.log(`ERROR\t${file}\t${err.line || ""}\t${message}`);
  }
}

process.exit(errors > 0 ? 1 : 0);
