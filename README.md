<p align="center">
  <a href="https://suvi-tiwary.github.io/tools_cruise/">
    <img src="https://raw.githubusercontent.com/suvi-tiwary/tools_cruise/main/docs/assets/images/banner.svg" alt="stream-cruise: zero-integration Rich text, print(), and system log streaming in Python" width="100%">
  </a>
</p>

<p align="center">
  <a href="https://pypi.org/project/stream-cruise/"><img src="https://img.shields.io/pypi/v/stream-cruise?color=06b6d4&label=pypi" alt="PyPI version"></a>
  <a href="https://pypi.org/project/stream-cruise/"><img src="https://img.shields.io/pypi/dm/stream-cruise?color=8b5cf6" alt="PyPI Downloads"></a>
  <a href="https://pypi.org/project/stream-cruise/"><img src="https://img.shields.io/pypi/pyversions/stream-cruise?color=6366f1" alt="Python versions"></a>
  <a href="https://github.com/suvi-tiwary/tools_cruise/actions/workflows/publish.yml"><img src="https://github.com/suvi-tiwary/tools_cruise/actions/workflows/publish.yml/badge.svg" alt="Release & Publish"></a>
  <a href="https://suvi-tiwary.github.io/tools_cruise/"><img src="https://img.shields.io/badge/docs-GitHub%20Pages-06b6d4.svg" alt="Documentation"></a>
  <a href="https://github.com/suvi-tiwary/tools_cruise/blob/main/LICENSE"><img src="https://img.shields.io/badge/License-MIT-ec4899.svg" alt="License: MIT"></a>
</p>

<p align="center">
  <a href="https://suvi-tiwary.github.io/tools_cruise/"><b>📖 Documentation</b></a> ·
  <a href="https://suvi-tiwary.github.io/tools_cruise/getting-started/">Getting started</a> ·
  <a href="https://suvi-tiwary.github.io/tools_cruise/zero-integration/">Zero-integration logs</a> ·
  <a href="https://suvi-tiwary.github.io/tools_cruise/playground/">Live playground</a> ·
  <a href="https://suvi-tiwary.github.io/tools_cruise/api/">API reference</a> ·
  <a href="https://pypi.org/project/stream-cruise/">PyPI</a>
</p>

<p align="center">
  <a href="https://suvi-tiwary.github.io/tools_cruise/"><img src="https://raw.githubusercontent.com/suvi-tiwary/tools_cruise/main/docs/assets/images/overview.svg" alt="stream-cruise architecture: enable_streaming() -> O(n) Rich Span Engine -> Live Terminal UI" width="100%"></a>
</p>

## Why stream-cruise?

- **Zero-integration global streaming.** Add one line (`enable_streaming()`) at the top of your script and every `print()` and Python `logging` record streams live—no rewriting call sites across your project. [Zero-integration guide →](https://suvi-tiwary.github.io/tools_cruise/zero-integration/)
- **Color-coded system logs.** `DEBUG`, `INFO`, `WARNING`, `ERROR`, and `CRITICAL` records stream automatically with Rich colors while safely handling raw brackets like `[0]` or `[/path]`.
- **Fast `O(n)` span engine (`v0.2.0`).** Renders Rich styles once per styled span instead of per character, includes a zero-delay fast path, and supports `chunk_size` for ultra-smooth bulk logs.
- **Try it in your browser.** Test Rich markup, simulated system logs, and `antigravity_prompt()` directly on the [Live Playground →](https://suvi-tiwary.github.io/tools_cruise/playground/).
- **Rich colors & font styles.** Full support for `[bold]`, `[italic]`, `[underline]`, hex colors, and base `style="..."` themes.
- **Interactive CLI included.** Ships with `antigravity_prompt()` and ready-to-use `stream-text` / `stream-cruise` terminal commands. [CLI reference →](https://suvi-tiwary.github.io/tools_cruise/cli/)

## See It in Action

```python
import logging
from stream_cruise import enable_streaming

enable_streaming(delay=0.02)

print("Starting application...")

logging.info("Database connected")
logging.warning("Cache usage is getting high [85%]")
logging.error("Connection failed")
```

Your existing `print()` and `logging` calls stay unchanged—`stream-cruise` handles the live terminal output automatically.

## Quick Start

```bash
pip install stream-cruise
```

### 1. Stream a Specific Block

```python
from stream_cruise import stream_output

with stream_output(delay=0.015, chunk_size=2):
    print("Only this block uses streaming")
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

## Explore the Documentation

<table>
  <tr>
    <td width="50%" valign="top">
      <a href="https://suvi-tiwary.github.io/tools_cruise/playground/"><img src="https://raw.githubusercontent.com/suvi-tiwary/tools_cruise/main/docs/assets/images/playground-preview.svg" alt="Interactive terminal playground preview"></a>
      <p><b><a href="https://suvi-tiwary.github.io/tools_cruise/playground/">Live Terminal Playground</a></b><br>Test Rich markup, delay, chunk size, and blast-off prompts directly in your browser.</p>
    </td>
    <td width="50%" valign="top">
      <a href="https://suvi-tiwary.github.io/tools_cruise/zero-integration/"><img src="https://raw.githubusercontent.com/suvi-tiwary/tools_cruise/main/docs/assets/images/overview.svg" alt="Zero-integration streaming architecture"></a>
      <p><b><a href="https://suvi-tiwary.github.io/tools_cruise/zero-integration/">Zero-Integration Log Streaming</a></b><br>One-line hook captures <code>print()</code> and <code>logging</code> safely without <code>MarkupError</code>.</p>
    </td>
  </tr>
</table>

| I want to... | Read |
|---|---|
| Install it and stream my first message | [Getting started](https://suvi-tiwary.github.io/tools_cruise/getting-started/) |
| Stream all `print()` and `logging` without editing code | [Zero-integration logs](https://suvi-tiwary.github.io/tools_cruise/zero-integration/) |
| Try `stream_text()` and `antigravity_prompt()` in my browser | [Live playground](https://suvi-tiwary.github.io/tools_cruise/playground/) |
| Use `stream-text` or `stream-cruise` from the shell | [CLI reference](https://suvi-tiwary.github.io/tools_cruise/cli/) |
| Browse every function and parameter | [API reference](https://suvi-tiwary.github.io/tools_cruise/api/) |

## CLI Commands

```bash
# Run the interactive prompt
stream-text

# Stream styled text with custom delay and chunk size
stream-text "[bold cyan]Deployment complete![/bold cyan]" --delay 0.02 --chunk-size 2

# Check installed version
stream-text --version
```

## Contributing

Contributions are welcome!

```bash
git clone https://github.com/suvi-tiwary/tools_cruise.git
cd tools_cruise
pip install -e ".[docs]"
python -m unittest discover -s tests -v
```

## License

[MIT](https://github.com/suvi-tiwary/tools_cruise/blob/main/LICENSE) © [Suvi Tiwary](https://github.com/suvi-tiwary)
