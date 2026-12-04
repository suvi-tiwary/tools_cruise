# Getting Started

## Installation

Install the latest release from PyPI:

```bash
pip install stream-cruise
```

Requires **Python 3.9+** and automatically installs `rich>=13.0.0`.

## Option 1: Stream Your Entire App in One Line

If you already have an application full of `print()` and `logging` calls and **don't want to rewrite them everywhere**, call `enable_streaming()` once at startup:

```python
import logging
from stream_cruise import enable_streaming

enable_streaming(delay=0.02)

print("All existing print() calls now stream live!")
logging.info("Database connected")
logging.warning("Retrying request [attempt 1/3]")
```

See [Zero-Integration Logs](zero-integration.md) for scoped `with stream_output():` usage and advanced options.

## Option 2: Stream Individual Rich Messages

Use `stream_text()` whenever you want full Rich markup control (`[bold]`, `[italic]`, `[underline]`, colors):

```python
from stream_cruise import stream_text

stream_text(
    "[bold cyan]Building[/bold cyan] [italic magenta]release package...[/italic magenta]",
    delay=0.03,
)

# Apply a base style to plain text
stream_text("All checks passed!", delay=0.02, style="bold green")
```

### Tuning Speed with `chunk_size`

For longer outputs or logs, increase `chunk_size` (added in `v0.2.0`) to emit multiple characters per tick:

```python
stream_text("Streaming a long report smoothly...", delay=0.015, chunk_size=3)
```

## Option 3: Interactive Astronaut Prompt

Run the built-in interactive prompt from Python or the terminal:

```python
from stream_cruise import antigravity_prompt

name = antigravity_prompt()
print(f"Welcome aboard, {name}!")
```
