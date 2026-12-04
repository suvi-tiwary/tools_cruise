/**
 * Node.js test demonstrating how a .js file with functions and console.log()
 * can stream output through the installed Python `stream-cruise` package.
 *
 * Run with:
 *   node tests/test_stream_from_js.js
 */

const assert = require("node:assert/strict");
const { spawnSync } = require("node:child_process");
const fs = require("node:fs");
const path = require("node:path");

function resolvePython() {
  const venvPython = path.join(__dirname, "..", ".venv", "Scripts", "python.exe");
  return fs.existsSync(venvPython) ? venvPython : "python";
}

function buildAppLogs() {
  console.log("[JS] Running buildAppLogs() in Node.js...");
  return [
    "JS function finished step 1",
    "JS function finished step 2",
  ];
}

function streamViaPython(messages) {
  const pythonExe = resolvePython();
  const pythonScript = `
import logging, sys
from stream_cruise import enable_streaming, stream_text

enable_streaming(delay=0.02)
stream_text("[bold cyan]Stream Cruise called from Node.js![/bold cyan]", delay=0.02)
for line in sys.argv[1:]:
    print(line)
logging.info("JS -> Python stream complete")
`;

  const result = spawnSync(pythonExe, ["-c", pythonScript, ...messages], {
    stdio: "inherit",
    encoding: "utf-8",
  });

  assert.equal(result.status, 0, "Python stream_cruise process should exit with 0");
}

function main() {
  const messages = buildAppLogs();
  streamViaPython(messages);
  console.log("[JS] Terminal streaming test passed.");
}

main();
