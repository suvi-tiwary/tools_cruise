![stream-cruise by tools-cruise poster](assets/images/poster.svg)

# What is `stream-cruise`?

**`stream-cruise`** makes Python terminal output appear smoothly character-by-character—just like an AI chat response—with terminal colors and font styles.

Instead of changing every `print()` or `logging` line across your project, add **one line** at the top of your file and your normal prints and system logs stream automatically.

<div class="grid cards" markdown>

-   :material-flash:{ .lg .middle } **One-Line Setup**

    ---

    Add `enable_streaming()` once and your existing `print()` and `logging` calls stream automatically.

-   :material-palette:{ .lg .middle } **Colors & Font Styles**

    ---

    Supports Rich colors, bold, italic, and underline—plus colored `INFO`, `WARNING`, and `ERROR` logs.

-   :material-speedometer:{ .lg .middle } **Time & Space Profiler (`measure`)**

    ---

    Track exact execution time and peak memory usage for DSA problems or tasks using `@measure` or `with measure():`.

-   :material-terminal:{ .lg .middle } **Built-in CLI**

    ---

    Run `stream-text` directly from your terminal for quick messages or an interactive blast-off prompt.

</div>

## Quick Example & Live Streaming Output

=== "Python Code"

    ```python
    import logging
    from stream_cruise import enable_streaming

    enable_streaming(delay=0.02)

    print("Starting application...")
    logging.info("Database connected")
    logging.warning("Memory usage at [85%]")
    ```

=== "CLI Command"

    ```bash
    stream-text "[bold cyan]Stream Cruise[/bold cyan] [italic magenta]is live![/italic magenta]" --delay 0.02
    ```

<div class="sc-output-wrap" data-delay="28" data-stream="Starting application...\n[bold green][INFO][/bold green] [dim cyan]app: [/dim cyan]Database connected\n[bold yellow][WARNING][/bold yellow] [dim cyan]cache: [/dim cyan]Memory usage at [85%]">
  <div class="sc-output-bar">
    <div class="sc-output-dots">
      <span class="sc-dot sc-dot-red"></span>
      <span class="sc-dot sc-dot-amber"></span>
      <span class="sc-dot sc-dot-green"></span>
      <span>Live Terminal Output (streaming)</span>
    </div>
    <button type="button" class="sc-replay-btn">Replay</button>
  </div>
  <div class="sc-output-screen"></div>
</div>

## Next Steps

- [Getting Started](getting-started.md) — Install `stream-cruise` and run your first script.
- [Logs & Stream Examples](examples.md) — See more Python & CLI streaming examples with live output.
