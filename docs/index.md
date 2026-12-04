<div class="sc-hero">
  <h1>stream-cruise</h1>
  <p>Zero-integration Rich text, <code>print()</code>, and Python system log streaming in the terminal.</p>
  <div class="sc-actions">
    <a href="getting-started/" class="md-button md-button--primary">Get Started</a>
    <a href="playground/" class="md-button">Live Playground</a>
    <a href="https://pypi.org/project/stream-cruise/" class="md-button">PyPI Package</a>
  </div>
</div>

<div class="grid cards" markdown>

-   :material-flash:{ .lg .middle } **Zero-Integration Logs**

    ---

    Add one line (`enable_streaming()`) at startup to stream every `print()` and `logging` message automatically.

    [:octicons-arrow-right-24: Zero-integration guide](zero-integration.md)

-   :material-speedometer:{ .lg .middle } **Fast `O(n)` Span Engine**

    ---

    Emits ANSI escape sequences once per styled span instead of per character, with `chunk_size` speed tuning.

    [:octicons-arrow-right-24: Architecture & engine](architecture.md)

-   :material-console-line:{ .lg .middle } **Live Terminal Playground**

    ---

    Test Rich colors, `chunk_size`, simulated system logs, and `antigravity_prompt()` directly in your browser.

    [:octicons-arrow-right-24: Open playground](playground.md)

-   :material-terminal:{ .lg .middle } **Built-in CLI & Prompt**

    ---

    Run `stream-text` from any shell to stream styled messages or launch the interactive astronaut prompt.

    [:octicons-arrow-right-24: CLI reference](cli.md)

</div>

## Quick Install

```bash
pip install stream-cruise
```

!!! info "Package name vs. GitHub repository"
    Install from PyPI using **`pip install stream-cruise`** (Python import: `from stream_cruise import enable_streaming, stream_text`). The GitHub repo is `tools_cruise`.

=== "Zero-Integration Mode"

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
