const { execSync } = require("node:child_process");

// stream-cruise is a Python package, so Node.js calls Python to run it.
function runDemo(name) {
  console.log("JS console.log: starting demo for", name);

  const pythonCode = [
    "from stream_cruise import enable_streaming, stream_text",
    "enable_streaming(delay=0.03)",
    `stream_text('[bold cyan]Hello ${name} from stream-cruise![/bold cyan]')`,
    "print('Python print() statement is streaming too!')",
  ].join("; ");

  execSync(`python -c "${pythonCode}"`, { stdio: "inherit" });
}

runDemo("Suvi");
