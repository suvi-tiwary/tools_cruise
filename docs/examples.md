# Logs & Stream Examples

## 1. Stream All System Logs & `print()` Automatically

Call `enable_streaming()` once at startup. Every `print()` and Python `logging` message streams automatically with color-coded levels:

```python
import logging
from stream_cruise import enable_streaming

enable_streaming(delay=0.02)

print("Starting task...")
logging.info("Connected to database")
logging.warning("Memory is at [85%]")
logging.error("Request timed out, retrying...")
```

<div class="sc-output-wrap" data-delay="25" data-stream="Starting task...\n[bold green][INFO][/bold green] [dim cyan]root: [/dim cyan]Connected to database\n[bold yellow][WARNING][/bold yellow] [dim cyan]root: [/dim cyan]Memory is at [85%]\n[bold red][ERROR][/bold red] [dim cyan]root: [/dim cyan]Request timed out, retrying...">
  <div class="sc-output-bar">
    <div class="sc-output-dots">
      <span class="sc-dot sc-dot-red"></span>
      <span class="sc-dot sc-dot-amber"></span>
      <span class="sc-dot sc-dot-green"></span>
      <span>System Logs Output</span>
    </div>
    <button type="button" class="sc-replay-btn">Replay</button>
  </div>
  <div class="sc-output-screen"></div>
</div>

---

## 2. Stream Only Inside a `with` Block

Use `stream_output()` when you want streaming only for one section of code:

```python
import logging
from stream_cruise import stream_output

print("This prints immediately.")

with stream_output(delay=0.02, chunk_size=2):
    print("This block streams smoothly!")
    logging.info("Step 1 complete")

print("Back to normal printing.")
```

<div class="sc-output-wrap" data-delay="24" data-stream="This prints immediately.\nThis block streams smoothly!\n[bold green][INFO][/bold green] [dim cyan]root: [/dim cyan]Step 1 complete\nBack to normal printing.">
  <div class="sc-output-bar">
    <div class="sc-output-dots">
      <span class="sc-dot sc-dot-red"></span>
      <span class="sc-dot sc-dot-amber"></span>
      <span class="sc-dot sc-dot-green"></span>
      <span>Block Output</span>
    </div>
    <button type="button" class="sc-replay-btn">Replay</button>
  </div>
  <div class="sc-output-screen"></div>
</div>

---

## 3. Stream Styled Text (`stream_text`)

=== "Rich Markup"

    ```python
    from stream_cruise import stream_text

    stream_text(
        "[bold cyan]Welcome![/bold cyan] [italic magenta]Streaming with colors[/italic magenta]",
        delay=0.03,
    )
    ```

=== "Base Style"

    ```python
    from stream_cruise import stream_text

    stream_text("All tests passed!", delay=0.02, style="bold green")
    ```

<div class="sc-output-wrap" data-delay="28" data-stream="[bold cyan]Welcome![/bold cyan] [italic magenta]Streaming with colors[/italic magenta]\n[bold green]All tests passed![/bold green]">
  <div class="sc-output-bar">
    <div class="sc-output-dots">
      <span class="sc-dot sc-dot-red"></span>
      <span class="sc-dot sc-dot-amber"></span>
      <span class="sc-dot sc-dot-green"></span>
      <span>Styled Text Output</span>
    </div>
    <button type="button" class="sc-replay-btn">Replay</button>
  </div>
  <div class="sc-output-screen"></div>
</div>

---

## 4. Event Streams & Async Streams

Pass a generator/event stream directly to `stream_text()`, or use `background=True` inside `asyncio` apps so `print()` and `logging` stream without blocking the event loop:

```python
import asyncio
from stream_cruise import enable_streaming, stream_text

def events():
    yield {"message": "[bold yellow]Step 1:[/bold yellow] Connecting...\n"}
    yield {"message": "[bold green]Step 2:[/bold green] Connected!"}

stream_text(events(), delay=0.02)

# Non-blocking print() streaming inside async functions
enable_streaming(delay=0.02, background=True)

async def token_stream():
    for word in ["Async ", "stream ", "works!"]:
        await asyncio.sleep(0.05)
        yield word

asyncio.run(stream_text(token_stream(), delay=0.02))
```

<div class="sc-output-wrap" data-delay="26" data-stream="[bold yellow]Step 1:[/bold yellow] Connecting...\n[bold green]Step 2:[/bold green] Connected!\n[bold cyan]Async stream works![/bold cyan]">
  <div class="sc-output-bar">
    <div class="sc-output-dots">
      <span class="sc-dot sc-dot-red"></span>
      <span class="sc-dot sc-dot-amber"></span>
      <span class="sc-dot sc-dot-green"></span>
      <span>Event &amp; Async Stream Output</span>
    </div>
    <button type="button" class="sc-replay-btn">Replay</button>
  </div>
  <div class="sc-output-screen"></div>
</div>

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
