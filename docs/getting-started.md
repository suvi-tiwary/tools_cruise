# Getting Started

## 1. Install `stream-cruise`

Install the package from PyPI:

```bash
pip install stream-cruise
```

!!! note "Package name on PyPI"
    Always install with **`pip install stream-cruise`**. Inside Python, import it as `from stream_cruise import enable_streaming, stream_text`.

---

## 2. Run Your First Script

=== "Stream Everything (`enable_streaming`)"

    ```python
    import logging
    from stream_cruise import enable_streaming

    enable_streaming(delay=0.02)

    print("Hello! Your terminal text is now streaming.")
    logging.info("Everything is working smoothly.")
    ```

=== "Stream One Message (`stream_text`)"

    ```python
    from stream_cruise import stream_text

    stream_text("[bold cyan]Hello![/bold cyan] [green]Streaming works![/green]", delay=0.03)
    ```

<div class="sc-output-wrap" data-delay="28" data-stream="Hello! Your terminal text is now streaming.\n[bold green][INFO][/bold green] [dim cyan]root: [/dim cyan]Everything is working smoothly.">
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

## 3. Try the Built-In CLI

Run the interactive astronaut prompt right from your terminal:

```bash
stream-text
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
