<div class="sc-hero">
  <h1>stream-cruise</h1>
  <p>Zero-integration Rich text, <code>print()</code>, and Python system log streaming in the terminal.</p>
  <div class="sc-actions">
    <a href="getting-started/" class="md-button md-button--primary">Get Started</a>
    <a href="playground/" class="md-button">Try Live Playground</a>
    <a href="https://pypi.org/project/stream-cruise/" class="md-button">PyPI Package</a>
  </div>
</div>

![stream-cruise architecture](assets/images/overview.svg)

## Why `stream-cruise`?

- **Zero-integration mode:** Add a single `enable_streaming()` call at startup and every `print()` and Python `logging` record streams live—without rewriting your existing codebase.
- **Color-coded system logs:** `DEBUG`, `INFO`, `WARNING`, `ERROR`, and `CRITICAL` logs stream with Rich level colors and safely ignore raw brackets like `[0]` or `[INFO]`.
- **Fast `O(n)` span engine (`v0.2.0`):** Emits ANSI codes once per styled segment rather than per character, includes a `delay=0` fast path, and supports `chunk_size` for bulk logs.
- **Interactive CLI included:** Ships with `antigravity_prompt()` and ready-to-use `stream-text` / `stream-cruise` terminal commands.

## Quick Install

```bash
pip install stream-cruise
```

=== "Zero-Integration Logs"

    ```python
    import logging
    from stream_cruise import enable_streaming

    enable_streaming(delay=0.02)

    print("Normal print() statements stream automatically!")
    logging.info("System startup complete")
    logging.warning("Cache threshold at [85%] — completely safe!")
    ```

=== "Explicit Rich Markup"

    ```python
    from stream_cruise import antigravity_prompt, stream_text

    stream_text(
        "[bold cyan]Stream Cruise[/bold cyan] [italic magenta]is live![/italic magenta]",
        delay=0.03,
    )
    antigravity_prompt()
    ```

=== "CLI"

    ```bash
    # Launch the interactive prompt
    stream-text

    # Stream styled text directly from your shell
    stream-text "[bold cyan]Deploy complete![/bold cyan]" --delay 0.02 --chunk-size 2
    ```
