# Different Streaming

## 1. Event Streams

**Why use it:** Sometimes your code sends small updates step by step (like `"Step 1: Loading..."`, `"Step 2: Ready!"`) instead of one big message. Pass any generator or event dictionary directly to `stream_text()` and each update prints the moment it arrives:

```python
from stream_cruise import stream_text

def events():
    yield {"message": "[bold yellow]Step 1:[/bold yellow] Connecting...\n"}
    yield {"message": "[bold green]Step 2:[/bold green] Connected!"}

stream_text(events(), delay=0.02)
```

<div class="sc-output-wrap" data-delay="26" data-stream="[bold yellow]Step 1:[/bold yellow] Connecting...\n[bold green]Step 2:[/bold green] Connected!">
  <div class="sc-output-bar">
    <div class="sc-output-dots">
      <span class="sc-dot sc-dot-red"></span>
      <span class="sc-dot sc-dot-amber"></span>
      <span class="sc-dot sc-dot-green"></span>
      <span>Event Stream Output</span>
    </div>
    <button type="button" class="sc-replay-btn">Replay</button>
  </div>
  <div class="sc-output-screen"></div>
</div>

---

## 2. Async Streams

**Why use it:** In `async` programs (`asyncio`), normal character-by-character pauses would freeze other tasks running at the same time. Turn on `background=True` or use `await stream_text(...)` so your async tasks keep running smoothly:

=== "Async print() & logs"

    ```python
    import asyncio
    from stream_cruise import enable_streaming

    enable_streaming(delay=0.03, background=True)

    async def fetch_data():
        print("Connecting to server...")
        await asyncio.sleep(1)
        print("Done!")

    asyncio.run(fetch_data())
    ```

=== "Async generator"

    ```python
    import asyncio
    from stream_cruise import stream_text

    async def token_stream():
        for word in ["Async ", "stream ", "works!"]:
            await asyncio.sleep(0.05)
            yield word

    asyncio.run(stream_text(token_stream(), delay=0.02))
    ```

<div class="sc-output-wrap" data-delay="26" data-stream="Connecting to server...\nDone!\n[bold cyan]Async stream works![/bold cyan]">
  <div class="sc-output-bar">
    <div class="sc-output-dots">
      <span class="sc-dot sc-dot-red"></span>
      <span class="sc-dot sc-dot-amber"></span>
      <span class="sc-dot sc-dot-green"></span>
      <span>Async Stream Output</span>
    </div>
    <button type="button" class="sc-replay-btn">Replay</button>
  </div>
  <div class="sc-output-screen"></div>
</div>

---

## 3. Time & Space (`measure`)

**Why use it:** Great for DSA questions, scripts, or installs when you want to see how fast your code ran and how much memory it used—without writing timers manually:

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
      <span>Time &amp; Space Output</span>
    </div>
    <button type="button" class="sc-replay-btn">Replay</button>
  </div>
  <div class="sc-output-screen"></div>
</div>

---

## 4. Shareable Terminal Reports (`export_terminal`)

**Why use it:** Copying raw terminal output into ChatGPT or sending it to teammates is messy. `export_terminal(last=5)` saves your last 5 runs into a clean `TERMINAL_REPORT.md` file with **User / Command** separated from **Output**:

=== "CLI (`--share`)"

    ```bash
    # Export your previous 5 runs to TERMINAL_REPORT.md
    stream-text --share 5
    ```

=== "Python (`export_terminal`)"

    ```python
    from stream_cruise import export_terminal

    export_terminal(last=5, output_file="TERMINAL_REPORT.md")
    ```

<div class="sc-output-wrap" data-delay="20" data-stream="[bold cyan]# Terminal Session Report (Last 5 Runs)[/bold cyan]\n[dim]User / Command and Output separated cleanly with zero ANSI clutter[/dim]\n[bold green]✓ Saved last 5 terminal runs to TERMINAL_REPORT.md[/bold green]">
  <div class="sc-output-bar">
    <div class="sc-output-dots">
      <span class="sc-dot sc-dot-red"></span>
      <span class="sc-dot sc-dot-amber"></span>
      <span class="sc-dot sc-dot-green"></span>
      <span>Markdown Export Output</span>
    </div>
    <button type="button" class="sc-replay-btn">Replay</button>
  </div>
  <div class="sc-output-screen"></div>
</div>
