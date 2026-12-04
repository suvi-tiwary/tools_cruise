<p align="center">
  <a href="https://github.com/suvi-tiwary/tools_cruise">
    <img src="https://raw.githubusercontent.com/suvi-tiwary/tools_cruise/main/docs/assets/images/banner.svg" alt="stream-cruise: zero-integration Rich text, print(), and system log streaming in Python" width="100%">
  </a>
</p>

<p align="center">
  <a href="https://pypi.org/project/stream-cruise/"><img src="https://img.shields.io/pypi/v/stream-cruise?color=06b6d4&label=pypi" alt="PyPI version"></a>
  <a href="https://pypi.org/project/stream-cruise/"><img src="https://img.shields.io/pypi/pyversions/stream-cruise?color=6366f1" alt="Python versions"></a>
  <a href="https://github.com/suvi-tiwary/tools_cruise/actions/workflows/publish.yml"><img src="https://github.com/suvi-tiwary/tools_cruise/actions/workflows/publish.yml/badge.svg" alt="Release & Publish"></a>
  <a href="https://github.com/suvi-tiwary/tools_cruise/blob/main/LICENSE"><img src="https://img.shields.io/badge/License-MIT-ec4899.svg" alt="License: MIT"></a>
</p>

<p align="center">
  <a href="#why-stream-cruise"><b>Features</b></a> ·
  <a href="#quick-start">Quick Start</a> ·
  <a href="#how-it-works-for-users">How It Works</a> ·
  <a href="#cli-reference">CLI</a> ·
  <a href="https://pypi.org/project/stream-cruise/">PyPI</a>
</p>

<p align="center">
  <img src="https://raw.githubusercontent.com/suvi-tiwary/tools_cruise/main/docs/assets/images/overview.svg" alt="stream-cruise architecture: enable_streaming() -> O(n) Rich Span Engine -> Live Terminal UI" width="100%">
</p>

## Why stream-cruise?

- **Zero-integration global streaming.** Add one line (`enable_streaming()`) at the top of your script and every `print()` and Python `logging` record streams live—no rewriting call sites across your project.
- **Color-coded system logs.** `DEBUG`, `INFO`, `WARNING`, `ERROR`, and `CRITICAL` records stream automatically with Rich colors while safely handling raw brackets like `[0]` or `[/path]`.
- **Fast `O(n)` span engine (`v0.2.0`).** Renders Rich styles once per styled span instead of per character, includes a zero-delay fast path, and supports `chunk_size` for ultra-smooth bulk logs.
- **Rich colors & font styles.** Full support for `[bold]`, `[italic]`, `[underline]`, hex colors, and base `style="..."` themes.
- **Interactive CLI included.** Ships with `antigravity_prompt()` and ready-to-use `stream-text` / `stream-cruise` terminal commands.

---

## Quick Start

### Install

```bash
pip install stream-cruise
```

### 1. Automatic Mode (Stream All `print()` & System Logs)

```python
import logging
from stream_cruise import enable_streaming

enable_streaming(delay=0.02)

print("Normal print() calls stream automatically!")
logging.info("System initialized")
logging.warning("Cache threshold at [85%] — still safe!")
```

Or scope streaming to a single block:

```python
from stream_cruise import stream_output

with stream_output(delay=0.015, chunk_size=2):
    print("Streamed cleanly inside this block")
```

### 2. Explicit Rich Streaming & Interactive Prompt

```python
from stream_cruise import antigravity_prompt, stream_text

stream_text(
    "[bold cyan]Stream Cruise[/bold cyan] [italic magenta]is live![/italic magenta]",
    delay=0.03,
)
antigravity_prompt()
```

---

## How It Works for Users

<table>
  <tr>
    <td width="50%" valign="top">
      <h3>Zero-Code-Rewrite Hook</h3>
      <p>Calling <code>enable_streaming()</code> wraps <code>sys.stdout</code> and attaches a Rich handler to Python's root logger. Your existing libraries and scripts stream immediately, and <code>disable_streaming()</code> restores everything cleanly.</p>
    </td>
    <td width="50%" valign="top">
      <h3>Single-Pass Rich Span Streaming</h3>
      <p>Rich markup is parsed into styled segments once. Escape codes are emitted per styled span rather than per character, keeping terminal output crisp and fast even on long logs.</p>
    </td>
  </tr>
  <tr>
    <td width="50%" valign="top">
      <h3>Bracket-Safe System Logs</h3>
      <p>System logs containing <code>items[0]</code>, timestamps like <code>[INFO]</code>, or invalid tags never crash with <code>MarkupError</code>—arbitrary output degrades safely to plain styled text.</p>
    </td>
    <td width="50%" valign="top">
      <h3>Built-in CLI Entry Points</h3>
      <p>Installing <code>stream-cruise</code> registers both <code>stream-text</code> and <code>stream-cruise</code> commands in your environment for instant demos and shell scripts.</p>
    </td>
  </tr>
</table>

---

## API & CLI Reference

| Function / Command | Purpose |
|---|---|
| `enable_streaming(delay=0.02, ...)` | Stream all `print()` and `logging` output globally |
| `disable_streaming()` | Restore default `sys.stdout`, `sys.stderr`, and `logging` |
| `stream_output(...)` | Context manager (`with stream_output():`) for scoped streaming |
| `is_streaming_enabled()` | Check whether global streaming is currently active |
| `stream_text(text, delay=0.03, ...)` | Stream a single Rich-styled string (`chunk_size` configurable) |
| `antigravity_prompt(delay=0.03)` | Run the interactive astronaut name & blast-off prompt |

### CLI Reference

```bash
# Run interactive blast-off prompt
stream-text

# Stream Rich-styled text with custom speed and chunk size
stream-text "[bold cyan]Deploy complete![/bold cyan]" --delay 0.02 --chunk-size 2

# Check installed version
stream-text --version
```

---

## License

[MIT](https://github.com/suvi-tiwary/tools_cruise/blob/main/LICENSE) © Suvi Tiwary
