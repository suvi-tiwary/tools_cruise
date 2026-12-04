# Architecture & `O(n)` Span Engine

Understanding how `stream-cruise` captures standard output and renders Rich styles cleanly without slowing down your application.

## End-to-End Flow

```mermaid
flowchart LR
    A["App print() / logging"] --> B{"enable_streaming() active?"}
    B -- "Yes (print)" --> C["_StreamingWriter"]
    B -- "Yes (logging)" --> D["_StreamingLogHandler"]
    C --> E["O(n) Rich Span Engine"]
    D --> E
    E --> F["Live Terminal Output"]
```

## Why `v0.2.0` Is Faster

In naive character streamers, each character runs a full layout and ANSI wrap pass (`O(n^2)` work on long strings and noisy escape sequences in the terminal buffer).

`stream-cruise` parses Rich markup into `Segment` objects once, computes ANSI start/reset escape sequences once per styled segment (`_style_affixes`), and writes characters in `chunk_size` slices:

| Mode | Behavior | Best For |
|---|---|---|
| `delay=0.03, chunk_size=1` | Smooth character-by-character typewriter effect | Interactive CLIs, prompts, demos |
| `delay=0.015, chunk_size=3` | Rapid multi-character streaming | Long system logs and build output |
| `delay=0` | Single-shot `console.print()` fast path | Tests, CI pipelines, instant output |

## Thread Safety & Clean Restoration

- `_StreamingWriter` uses a `threading.local()` re-entrancy guard so nested writes never recurse infinitely.
- `disable_streaming()` restores original `sys.stdout`, `sys.stderr`, root logger level, and detached `StreamHandler`s under a lock (`_session_lock`).
