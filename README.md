# stream-cruise

Stream Rich-styled text, `print()` output, and Python system logs character-by-character in the terminal.

## Installation

```bash
pip install stream-cruise
```

## Zero-Integration Mode (Stream All Logs & `print()`)

Add a single line at the start of your app—every `print()` call and Python `logging` message streams character-by-character automatically with color-coded log levels:

```python
import logging
from stream_cruise import enable_streaming

enable_streaming(delay=0.02)

print("Normal print() statements stream automatically!")
logging.info("System startup complete")
logging.warning("Low fuel warning")
```

Or scope it to a `with` block:

```python
from stream_cruise import stream_output

with stream_output(delay=0.02):
    print("Streamed inside this block")
```

## Explicit Streaming & Interactive Prompt

```python
from stream_cruise import antigravity_prompt, stream_text

stream_text("[bold cyan]Hello[/bold cyan] [italic magenta]World![/italic magenta]", delay=0.03)
antigravity_prompt()
```

## CLI Usage

```bash
# Run the interactive blast-off prompt
stream-text

# Stream a styled message from the command line
stream-text "[bold green]Deployment complete![/bold green]" --delay 0.02
```
