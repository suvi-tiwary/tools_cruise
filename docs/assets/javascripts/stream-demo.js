// Live character-by-character terminal output player for docs pages
(function () {
  const COLOR_MAP = {
    cyan: "#22d3ee",
    magenta: "#e879f9",
    green: "#34d399",
    yellow: "#fbbf24",
    red: "#fb7185",
    blue: "#38bdf8",
    white: "#f8fafc",
    dim: "#94a3b8",
  };

  function parseTokens(input) {
    const tokens = [];
    const regex = /\[(\/?)([^\]]+)\]/g;
    const stack = [];
    let last = 0;
    let match;

    while ((match = regex.exec(input)) !== null) {
      if (match.index > last) {
        tokens.push({ text: input.slice(last, match.index), styles: stack.flat() });
      }
      const closing = match[1] === "/";
      const parts = match[2].trim().split(/\s+/);
      const valid = parts.every(
        (p) => p === "bold" || p === "italic" || p === "underline" || p === "dim" || Boolean(COLOR_MAP[p])
      );
      if (!valid) {
        tokens.push({ text: match[0], styles: stack.flat() });
      } else if (closing) {
        if (stack.length > 0) stack.pop();
      } else {
        stack.push(parts);
      }
      last = regex.lastIndex;
    }

    if (last < input.length) {
      tokens.push({ text: input.slice(last), styles: stack.flat() });
    }
    return tokens;
  }

  function styleSpan(span, styles) {
    for (const s of styles) {
      if (s === "bold") span.style.fontWeight = "700";
      else if (s === "italic") span.style.fontStyle = "italic";
      else if (s === "underline") span.style.textDecoration = "underline";
      else if (s === "dim") span.style.opacity = "0.72";
      else if (COLOR_MAP[s]) span.style.color = COLOR_MAP[s];
    }
  }

  function sleep(ms) {
    return new Promise((r) => setTimeout(r, ms));
  }

  async function playBox(box) {
    const screen = box.querySelector(".sc-output-screen");
    const raw = (box.dataset.stream || "").replace(/\\n/g, "\n");
    const delay = Number(box.dataset.delay || 26);
    const runId = String(Number(box.dataset.runId || "0") + 1);
    box.dataset.runId = runId;

    screen.innerHTML = "";
    const cursor = document.createElement("span");
    cursor.className = "sc-cursor";
    screen.appendChild(cursor);

    for (const token of parseTokens(raw)) {
      if (box.dataset.runId !== runId) return;
      const span = document.createElement("span");
      styleSpan(span, token.styles);
      screen.insertBefore(span, cursor);

      for (let i = 0; i < token.text.length; i++) {
        if (box.dataset.runId !== runId) return;
        span.textContent += token.text[i];
        if (delay > 0) await sleep(delay);
      }
    }
    cursor.remove();
  }

  function initOutputs() {
    document.querySelectorAll(".sc-output-wrap").forEach((box) => {
      if (box.dataset.bound === "true") return;
      box.dataset.bound = "true";

      const btn = box.querySelector(".sc-replay-btn");
      btn?.addEventListener("click", () => playBox(box));
      playBox(box);
    });
  }

  if (typeof document$ !== "undefined") {
    document$.subscribe(initOutputs);
  } else {
    document.addEventListener("DOMContentLoaded", initOutputs);
  }
})();
