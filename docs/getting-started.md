# Getting Started

## 1. Install `stream-cruise`

Install from PyPI:

```bash
pip install stream-cruise
```

*(Requires Python 3.9+ and automatically installs `rich` for you.)*

---

## 2. Enable Across Your Whole Codebase

You only call `enable_streaming()` **once** at the top of your main file (`main.py`). Every `print()` and `logging` call in any imported file (`hello.py`, `utils.py`, `dsa.py`, etc.) streams automatically:

=== "main.py (Entry File)"

    ```python
    import logging
    from stream_cruise import enable_streaming

    # One line enables streaming + default cyan color across your whole codebase!
    enable_streaming(delay=0.02, style="cyan")

    import hello  # hello.py just calls print("Hello World") -> streams automatically!
    logging.info("Everything is working smoothly.")
    ```

=== "hello.py (Any Other File)"

    ```python
    # No stream_cruise import needed here!
    print("Hello World")
    ```

<div class="sc-output-wrap" data-delay="26" data-stream="[cyan]Hello World[/cyan]\n[bold green][INFO][/bold green] [dim cyan]root: [/dim cyan]Everything is working smoothly.">
  <div class="sc-output-bar">
    <div class="sc-output-dots">
      <span class="sc-dot sc-dot-red"></span>
      <span class="sc-dot sc-dot-amber"></span>
      <span class="sc-dot sc-dot-green"></span>
      <span>Terminal Output</span>
    </div>
    <button type="button" class="sc-replay-btn">Replay</button>
  </div>
  <div class="sc-output-screen"></div>
</div>

---

## 3. Built-in CLI (`stream-text`)

Run the interactive prompt or stream any message right from your terminal:

```bash
# Interactive blast-off prompt
stream-text

# Stream custom styled text
stream-text "[bold green]Build finished![/bold green]" --delay 0.02 --chunk-size 2

# Check installed version
stream-text --version
```

<div class="sc-output-wrap" data-delay="26" data-stream="[bold magenta]What is your name, astronaut?[/bold magenta] [bold cyan]Suvi[/bold cyan]\n[bold green]Copy that,[/bold green] [bold underline cyan]Suvi[/bold underline cyan]! [italic white]All systems are nominal.[/italic white]\n[bold yellow]Ignition sequence start:[/bold yellow] 3... 2... 1...\n🚀 [bold red]BLAST OFF![/bold red] [bold magenta]Have a stellar flight into orbit, Suvi! ✨[/bold magenta]">
  <div class="sc-output-bar">
    <div class="sc-output-dots">
      <span class="sc-dot sc-dot-red"></span>
      <span class="sc-dot sc-dot-amber"></span>
      <span class="sc-dot sc-dot-green"></span>
      <span>CLI Output (stream-text)</span>
    </div>
    <button type="button" class="sc-replay-btn">Replay</button>
  </div>
  <div class="sc-output-screen"></div>
</div>
