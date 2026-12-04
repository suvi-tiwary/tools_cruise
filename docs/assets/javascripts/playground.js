// Interactive Live Stream Playground for stream-cruise docs
(function () {
  const COLOR_MAP = {
    cyan: "#22d3ee",
    bright_cyan: "#67e8f9",
    magenta: "#e879f9",
    bright_magenta: "#f0abfc",
    green: "#34d399",
    bright_green: "#6ee7b7",
    yellow: "#fbbf24",
    bright_yellow: "#fde047",
    red: "#f87171",
    bright_red: "#fb7185",
    blue: "#60a5fa",
    bright_blue: "#93c5fd",
    white: "#f8fafc",
    dark_orange: "#fb923c",
    dim: "#94a3b8",
  };

  let activeRunId = 0;

  function parseRichMarkup(input) {
    const tokens = [];
    const tagRegex = /\[(\/?)([^\]]+)\]/g;
    const styleStack = [];
    let lastIndex = 0;
    let match;

    while ((match = tagRegex.exec(input)) !== null) {
      if (match.index > lastIndex) {
        tokens.push({
          text: input.slice(lastIndex, match.index),
          styles: styleStack.flat(),
        });
      }

      const isClosing = match[1] === "/";
      const tagBody = match[2].trim();
      const parts = tagBody.split(/\s+/);
      const isKnown = parts.every(
        (p) =>
          p === "bold" ||
          p === "italic" ||
          p === "underline" ||
          p === "dim" ||
          p === "reverse" ||
          Boolean(COLOR_MAP[p])
      );

      if (!isKnown) {
        tokens.push({ text: match[0], styles: styleStack.flat() });
      } else if (isClosing) {
        if (styleStack.length > 0) styleStack.pop();
      } else {
        styleStack.push(parts);
      }

      lastIndex = tagRegex.lastIndex;
    }

    if (lastIndex < input.length) {
      tokens.push({
        text: input.slice(lastIndex),
        styles: styleStack.flat(),
      });
    }
    return tokens;
  }

  function applyStyles(span, styles) {
    for (const s of styles) {
      if (s === "bold") span.style.fontWeight = "700";
      else if (s === "italic") span.style.fontStyle = "italic";
      else if (s === "underline") span.style.textDecoration = "underline";
      else if (s === "dim") span.style.opacity = "0.7";
      else if (s === "reverse") {
        span.style.backgroundColor = "#fb7185";
        span.style.color = "#0b1026";
        span.style.padding = "0 4px";
        span.style.borderRadius = "3px";
      } else if (COLOR_MAP[s]) {
        span.style.color = COLOR_MAP[s];
      }
    }
  }

  function sleep(ms) {
    return new Promise((resolve) => setTimeout(resolve, ms));
  }

  async function streamIntoTerminal(terminal, rawText, delayMs, chunkSize, append = false) {
    const runId = ++activeRunId;
    if (!append) terminal.innerHTML = "";

    const cursor = document.createElement("span");
    cursor.className = "sc-cursor";
    terminal.appendChild(cursor);

    const tokens = parseRichMarkup(rawText);
    for (const token of tokens) {
      if (runId !== activeRunId) return;
      const span = document.createElement("span");
      applyStyles(span, token.styles);
      terminal.insertBefore(span, cursor);

      for (let i = 0; i < token.text.length; i += chunkSize) {
        if (runId !== activeRunId) return;
        span.textContent += token.text.slice(i, i + chunkSize);
        if (delayMs > 0) await sleep(delayMs);
      }
    }
    cursor.remove();
  }

  function initPlayground() {
    const terminal = document.getElementById("sc-terminal");
    const input = document.getElementById("sc-markup-input");
    const delayInput = document.getElementById("sc-delay-input");
    const chunkInput = document.getElementById("sc-chunk-input");
    const nameInput = document.getElementById("sc-name-input");
    const runBtn = document.getElementById("sc-run-stream");
    const logsBtn = document.getElementById("sc-run-logs");
    const promptBtn = document.getElementById("sc-run-prompt");

    if (!terminal || terminal.dataset.bound === "true") return;
    terminal.dataset.bound = "true";

    const getDelay = () => Math.max(0, Number(delayInput?.value ?? 25));
    const getChunk = () => Math.max(1, Number(chunkInput?.value ?? 1));

    runBtn?.addEventListener("click", () => {
      streamIntoTerminal(terminal, input.value, getDelay(), getChunk(), false);
    });

    logsBtn?.addEventListener("click", () => {
      const sampleLogs =
        "[bold green][INFO][/bold green] [dim cyan]app.startup: [/dim cyan]enable_streaming() active — capturing print() & logging\n" +
        "[bold green][INFO][/bold green] [dim cyan]worker.queue: [/dim cyan]Processed items [0..24] cleanly without MarkupError\n" +
        "[bold yellow][WARNING][/bold yellow] [dim cyan]cache.store: [/dim cyan]Memory usage at [82%]\n" +
        "[bold red][ERROR][/bold red] [dim cyan]gateway: [/dim cyan]Retrying upstream connection...";
      streamIntoTerminal(terminal, sampleLogs, getDelay(), getChunk(), false);
    });

    promptBtn?.addEventListener("click", () => {
      const name = (nameInput?.value || "").trim() || "Explorer";
      const script =
        `[bold magenta]What is your name, astronaut?[/bold magenta] [bold cyan]${name}[/bold cyan]\n` +
        `[bold green]Copy that,[/bold green] [bold underline cyan]${name}[/bold underline cyan]! [italic white]All systems are nominal.[/italic white]\n` +
        `[bold yellow]Ignition sequence start:[/bold yellow] [bold bright_yellow]3...[/bold bright_yellow] [bold dark_orange]2...[/bold dark_orange] [bold red]1...[/bold red]\n` +
        `🚀 [bold reverse] BLAST OFF! [/bold reverse] [bold bright_magenta]Have a stellar flight into orbit, ${name}! ✨[/bold bright_magenta]`;
      streamIntoTerminal(terminal, script, getDelay(), getChunk(), false);
    });
  }

  if (typeof document$ !== "undefined") {
    document$.subscribe(initPlayground);
  } else {
    document.addEventListener("DOMContentLoaded", initPlayground);
  }
})();
