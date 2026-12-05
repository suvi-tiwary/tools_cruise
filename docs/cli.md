# Built-in CLI & Prompt

Installing `stream-cruise` registers two terminal commands: `stream-text` and `stream-cruise`.

## Interactive Prompt

Run without arguments to start the interactive greeting and blast-off message:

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

## Stream Text from Shell

```bash
# Stream a styled message
stream-text "[bold green]Build finished![/bold green]" --delay 0.02

# Stream faster (2 characters per tick)
stream-text "[bold cyan]Fast streaming![/bold cyan]" --delay 0.015 --chunk-size 2

# Check installed version
stream-text --version
```

| Flag | Default | Description |
|---|---|---|
| `text` | `None` | Text to stream (omit for interactive prompt) |
| `-d`, `--delay` | `0.03` | Seconds between streamed chunks |
| `-c`, `--chunk-size` | `1` | Characters emitted per tick |
| `-s`, `--style` | `None` | Base Rich style (e.g. `"bold cyan"`) |
| `--no-markup` | `False` | Print `[...]` brackets literally |
| `-V`, `--version` | — | Show installed version |
