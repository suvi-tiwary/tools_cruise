# Logs & Stream Examples

## 1. Measure Time & Space (`measure`)

Track how much **time** (`us`, `ms`, `s`) and **memory space** (`B`, `KB`, `MB`) a DSA solution, install step, or any code block uses—and stream the result beautifully:

=== "Decorator (`@measure`)"

    ```python
    from stream_cruise import measure

    @measure("DSA: Two Sum")
    def two_sum(nums, target):
        seen = {}
        for i, num in enumerate(nums):
            if target - num in seen:
                return seen[target - num], i
            seen[num] = i

    two_sum(list(range(10_000)), 19_997)
    ```

=== "Context Block (`with measure()`)"

    ```python
    from stream_cruise import measure

    with measure("Sort 20k items") as stats:
        data = sorted(range(20_000, 0, -1))

    print(f"Elapsed: {stats.elapsed_ms:.2f} ms, Peak: {stats.peak_bytes} bytes")
    ```

<div class="sc-output-wrap" data-delay="24" data-stream="[bold cyan]DSA: Two Sum[/bold cyan]  [bold green]✓ DONE[/bold green]\n  [dim]Time :[/dim] [bold yellow]2.15 ms[/bold yellow]\n  [dim]Space:[/dim] [bold magenta]412.50 KB peak[/bold magenta] [dim](net +128 B)[/dim]">
  <div class="sc-output-bar">
    <div class="sc-output-dots">
      <span class="sc-dot sc-dot-red"></span>
      <span class="sc-dot sc-dot-amber"></span>
      <span class="sc-dot sc-dot-green"></span>
      <span>Time &amp; Space Profiler Output</span>
    </div>
    <button type="button" class="sc-replay-btn">Replay</button>
  </div>
  <div class="sc-output-screen"></div>
</div>

---

## 2. Stream All System Logs & `print()` Automatically

Call `enable_streaming()` once at startup. Every `print()` and Python `logging` message across your codebase streams automatically with color-coded levels:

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

## 3. Stream Only Inside a `with` Block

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
