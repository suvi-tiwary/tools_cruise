<p align="center">
  <a href="https://suvi-tiwary.github.io/tools_cruise/">
    <img src="https://raw.githubusercontent.com/suvi-tiwary/tools_cruise/main/docs/assets/images/poster.svg" alt="stream-cruise by tools-cruise poster" width="100%">
  </a>
</p>

<p align="center">
  <a href="https://pypi.org/project/stream-cruise/"><img src="https://img.shields.io/pypi/v/stream-cruise?color=0d9488&label=pypi" alt="PyPI version"></a>
  <a href="https://github.com/suvi-tiwary/tools_cruise/actions/workflows/publish.yml"><img src="https://github.com/suvi-tiwary/tools_cruise/actions/workflows/publish.yml/badge.svg" alt="Release & Publish"></a>
  <a href="https://pypi.org/project/stream-cruise/"><img src="https://img.shields.io/pypi/pyversions/stream-cruise?color=0f766e" alt="Python versions"></a>
  <a href="https://suvi-tiwary.github.io/tools_cruise/"><img src="https://img.shields.io/badge/docs-GitHub%20Pages-0d9488.svg" alt="Documentation"></a>
  <a href="https://github.com/suvi-tiwary/tools_cruise/blob/main/LICENSE"><img src="https://img.shields.io/badge/License-MIT-f59e0b.svg" alt="License: MIT"></a>
</p>

<p align="center">
  <a href="https://suvi-tiwary.github.io/tools_cruise/"><b>Home</b></a> ·
  <a href="https://suvi-tiwary.github.io/tools_cruise/getting-started/">Getting Started</a> ·
  <a href="https://suvi-tiwary.github.io/tools_cruise/examples/">Logs &amp; Stream Examples</a> ·
  <a href="https://pypi.org/project/stream-cruise/">PyPI</a>
</p>

---

## About `stream-cruise`

**`stream-cruise`** makes Python terminal output appear smoothly character-by-character with colors and font styles—like an AI chat interface.

Add **one line** at the top of your script and your normal `print()` statements and Python system logs stream automatically, with no need to rewrite code across your whole project.

---

## Getting Started & Install

Install from PyPI:

```bash
pip install stream-cruise
```

Create a quick script and run it:

```python
import logging
from stream_cruise import enable_streaming

enable_streaming(delay=0.02)

print("Hello from stream-cruise!")
logging.info("Your terminal logs are now streaming!")
```

---

## Logs & Stream Examples

### 1. Stream All System Logs & `print()`

```python
import logging
from stream_cruise import enable_streaming

enable_streaming(delay=0.02)

print("Starting application...")
logging.info("Database connected")
logging.warning("Cache usage at [85%]")
logging.error("Connection timed out")
```

### 2. Stream Only a `with` Block

```python
from stream_cruise import stream_output

with stream_output(delay=0.02, chunk_size=2):
    print("Only this block streams!")
```

### 3. Stream Styled Text & Interactive Prompt

```python
from stream_cruise import antigravity_prompt, stream_text

stream_text("[bold cyan]Stream Cruise[/bold cyan] [italic magenta]is live![/italic magenta]", delay=0.03)
antigravity_prompt()
```

### 4. Terminal CLI

```bash
# Interactive blast-off prompt
stream-text

# Stream custom styled text
stream-text "[bold green]Deployment complete![/bold green]" --delay 0.02 --chunk-size 2
```

---

## Documentation

Read the full guide at **[suvi-tiwary.github.io/tools_cruise](https://suvi-tiwary.github.io/tools_cruise/)**:
- [Home](https://suvi-tiwary.github.io/tools_cruise/)
- [Getting Started](https://suvi-tiwary.github.io/tools_cruise/getting-started/)
- [Logs & Stream Examples](https://suvi-tiwary.github.io/tools_cruise/examples/)

## License

[MIT](https://github.com/suvi-tiwary/tools_cruise/blob/main/LICENSE) © [Suvi Tiwary](https://github.com/suvi-tiwary)
