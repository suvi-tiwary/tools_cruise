![stream-cruise by tools-cruise poster](assets/images/poster.svg)

# What is `stream-cruise`?

**`stream-cruise`** makes Python terminal output appear smoothly character-by-character—just like an AI chat response—with terminal colors and font styles.

Add **one line** at the top of your main file (`main.py`), and every `print()`, Python system log, event stream, and time/space check across your codebase streams automatically.

<div class="grid cards" markdown>

-   :material-flash:{ .lg .middle } **One-Line Codebase Setup**

    ---

    Add `enable_streaming()` once in `main.py` and all imported files stream automatically.

    [:octicons-arrow-right-24: Getting Started](getting-started/index.md)

-   :material-console:{ .lg .middle } **System Logs & `print()`**

    ---

    Automatically streams `print()` and colored `INFO`, `WARNING`, and `ERROR` logs.

    [:octicons-arrow-right-24: Logs & print()](examples/logs.md)

-   :material-speedometer:{ .lg .middle } **Time & Space (`measure`)**

    ---

    Track exact execution time and peak memory usage for DSA problems or tasks.

    [:octicons-arrow-right-24: Time & Space](examples/measure.md)

-   :material-sync:{ .lg .middle } **Event & Async Streams**

    ---

    Stream sync generators, event dicts, and `asyncio` streams without blocking.

    [:octicons-arrow-right-24: Event & Async](examples/async-events.md)

</div>

## Quick Stream Test

```python
import logging
from stream_cruise import disable_streaming, enable_streaming, stream_text

enable_streaming(delay=0.02)

print("Hello! Normal print() is working!")
logging.info("System log INFO is working!")
logging.warning("System log WARNING is working!")

disable_streaming()
stream_text("Stream Cruise is working!", delay=0.02, style="bold cyan")
```

<div class="sc-output-wrap" data-delay="26" data-stream="Hello! Normal print() is working!\n[bold green][INFO][/bold green] [dim cyan]root: [/dim cyan]System log INFO is working!\n[bold yellow][WARNING][/bold yellow] [dim cyan]root: [/dim cyan]System log WARNING is working!\n[bold cyan]Stream Cruise is working![/bold cyan]">
  <div class="sc-output-bar">
    <div class="sc-output-dots">
      <span class="sc-dot sc-dot-red"></span>
      <span class="sc-dot sc-dot-amber"></span>
      <span class="sc-dot sc-dot-green"></span>
      <span>Live Terminal Output</span>
    </div>
    <button type="button" class="sc-replay-btn">Replay</button>
  </div>
  <div class="sc-output-screen"></div>
</div>
