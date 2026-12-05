# Logs & Examples

## 1. System Logs & `print()`

Call `enable_streaming()` once at startup. Every `print()` and Python `logging` record streams automatically with color-coded levels:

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

## 2. Collapse Repeated Errors (`x50`)

If the same error repeats in a loop (for example 50 times), `stream-cruise` collapses duplicates automatically and shows a **bold red `x50`** counter instead of flooding your terminal:

```python
import logging
from stream_cruise import enable_streaming

enable_streaming(delay=0.02)

for _ in range(50):
    logging.error("Connection timed out")
```

<div class="sc-output-wrap" data-delay="22" data-stream="[bold red][ERROR][/bold red] [dim cyan]root: [/dim cyan][red]Connection timed out[/red] [bold red]x50[/bold red]">
  <div class="sc-output-bar">
    <div class="sc-output-dots">
      <span class="sc-dot sc-dot-red"></span>
      <span class="sc-dot sc-dot-amber"></span>
      <span class="sc-dot sc-dot-green"></span>
      <span>Collapsed Error Output</span>
    </div>
    <button type="button" class="sc-replay-btn">Replay</button>
  </div>
  <div class="sc-output-screen"></div>
</div>

---

## 3. Block Streaming (`stream_output`)

Use `stream_output()` when you only want streaming for one section of code:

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

## 4. Styled Text (`stream_text`)

Use `stream_text()` whenever you want Rich colors and font styles (bold, italic, underline), or run `antigravity_prompt()` for an interactive greeting:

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

    stream_text("Stream Cruise is working!", delay=0.02, style="bold cyan")
    ```

=== "Interactive Prompt"

    ```python
    from stream_cruise import antigravity_prompt

    name = antigravity_prompt()
    ```

<div class="sc-output-wrap" data-delay="28" data-stream="[bold cyan]Welcome![/bold cyan] [italic magenta]Streaming with colors[/italic magenta]\n[bold cyan]Stream Cruise is working![/bold cyan]">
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
