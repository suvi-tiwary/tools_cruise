# CLI Reference

Installing `stream-cruise` registers two identical CLI commands in your environment:

- `stream-text`
- `stream-cruise`

## Commands

### Interactive Prompt (Default)

Running with no text argument launches `antigravity_prompt()`:

```bash
stream-text
```

### Stream Text from the Shell

```bash
stream-text "[bold cyan]Deployment finished![/bold cyan]"
```

## Flags

| Flag | Default | Description |
|---|---|---|
| `text` | `None` | Optional Rich-styled text to stream. Omit to launch `antigravity_prompt()`. |
| `-d`, `--delay` | `0.03` | Seconds to pause between streamed chunks. |
| `-c`, `--chunk-size` | `1` | Number of characters emitted per tick. |
| `-s`, `--style` | `None` | Base Rich style applied to the text (e.g. `"bold green"`). |
| `--no-markup` | `False` | Print `[...]` brackets literally without Rich markup parsing. |
| `-V`, `--version` | — | Print the installed version (`stream-text 0.2.0`) and exit. |

## Examples

```bash
# Fast bulk-style streaming (2 chars every 15ms)
stream-text "[bold green]All 14 tests passed![/bold green]" -d 0.015 -c 2

# Literal brackets with base style
stream-text "Array index [0] ready" --no-markup --style "italic yellow"

# Check version
stream-text --version
```
