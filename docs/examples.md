# Logs & Stream Examples

## 1. Stream All System Logs & `print()` Automatically

Call `enable_streaming()` once at the start of your program. Every `print()` and `logging` message after that streams automatically:

```python
import logging
from stream_cruise import enable_streaming

enable_streaming(delay=0.02)

print("Starting task...")
logging.info("Connected to database")
logging.warning("Memory is at [85%]")
logging.error("Request timed out, retrying...")
```

To turn streaming back off later, call `disable_streaming()`:

```python
from stream_cruise import disable_streaming

disable_streaming()
```

---

## 2. Stream Only Inside a `with` Block

If you only want streaming for one part of your script, use `stream_output()`:

```python
import logging
from stream_cruise import stream_output

print("This prints immediately.")

with stream_output(delay=0.02, chunk_size=2):
    print("This block streams smoothly!")
    logging.info("Step 1 complete")

print("Back to normal printing.")
```

---

## 3. Stream Styled Text (`stream_text`)

Use `stream_text()` when you want custom Rich colors and font styles (bold, italic, underline):

```python
from stream_cruise import stream_text

stream_text(
    "[bold cyan]Welcome![/bold cyan] [italic magenta]Streaming with colors[/italic magenta]",
    delay=0.03,
)

stream_text(
    "All tests passed!",
    delay=0.02,
    style="bold green",
)
```

---

## 4. Interactive Prompt (`antigravity_prompt`)

Ask the user for their name and stream a colorful blast-off message:

```python
from stream_cruise import antigravity_prompt

name = antigravity_prompt()
```

---

## 5. Terminal CLI Examples

```bash
# Run the interactive prompt
stream-text

# Stream a custom message
stream-text "[bold green]Build finished![/bold green]" --delay 0.02

# Stream faster (2 characters at a time)
stream-text "[bold cyan]Fast streaming![/bold cyan]" --delay 0.015 --chunk-size 2

# Check your installed version
stream-text --version
```
