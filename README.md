<p align="center">
  <a href="https://suvi-tiwary.github.io/tools_cruise/">
    <img src="https://raw.githubusercontent.com/suvi-tiwary/tools_cruise/main/docs/assets/images/poster.svg" alt="stream-cruise by tools-cruise poster" width="100%">
  </a>
</p>

<p align="center">
  <a href="https://pypi.org/project/stream-cruise/"><img src="https://img.shields.io/pypi/v/stream-cruise?color=0d9488&label=pypi" alt="PyPI version"></a>
  <a href="https://github.com/suvi-tiwary/tools_cruise/actions/workflows/publish.yml"><img src="https://github.com/suvi-tiwary/tools_cruise/actions/workflows/publish.yml/badge.svg" alt="Release & Publish"></a>
  <a href="https://pypi.org/project/stream-cruise/"><img src="https://img.shields.io/pypi/pyversions/stream-cruise?color=0f766e" alt="Python versions"></a>
  <a href="https://suvi-tiwary.github.io/tools_cruise/"><img src="https://img.shields.io/badge/docs-GitHub%20Pages-0d9488.svg" alt="Documentation"></a>
  <a href="https://github.com/suvi-tiwary/tools_cruise/blob/main/LICENSE"><img src="https://img.shields.io/badge/License-MIT-f59e0b.svg" alt="License: MIT"></a>
</p>

<p align="center">
  <a href="https://suvi-tiwary.github.io/tools_cruise/"><b>Home</b></a> ·
  <a href="https://suvi-tiwary.github.io/tools_cruise/getting-started/">Getting Started</a> ·
  <a href="https://suvi-tiwary.github.io/tools_cruise/examples/">Logs &amp; Examples</a> ·
  <a href="https://suvi-tiwary.github.io/tools_cruise/streaming/">Different Streaming</a> ·
  <a href="https://suvi-tiwary.github.io/tools_cruise/llm-streaming/">LLM Streaming</a> ·
  <a href="https://pypi.org/project/stream-cruise/">PyPI</a>
</p>

---

## About `stream-cruise`

**`stream-cruise`** makes Python terminal output appear smoothly character-by-character with colors and font styles—like an AI chat interface.

Add **one line** at the top of your main file (`main.py`), and every `print()`, Python system log, LLM stream, time/space check, and shareable report across your project works automatically.

---

## Getting Started & Install

```bash
pip install stream-cruise
```

### Quick Stream Test

```python
import logging
from stream_cruise import disable_streaming, enable_streaming, stream_text

enable_streaming(delay=0.02)

print("Hello! Normal print() is working!")
logging.info("System log INFO is working!")
logging.warning("System log WARNING is working!")

disable_streaming()
stream_text("Stream Cruise is working!", delay=0.02, style="bold cyan")
```

### Enable Across Your Whole Codebase (One File Only)

You do **not** need `enable_streaming()` in every file—put it once in `main.py` and import your other files normally:

```python
# main.py
from stream_cruise import enable_streaming

enable_streaming(delay=0.02, style="cyan")  # applies to ALL imported files too!

import hello       # hello.py has only print("Hello World") -> streams in cyan!
import dsa_solver  # all print() and logging inside dsa_solver.py stream too!
```

### Fast LLM Streaming (OpenAI, Gemini, Ollama, LangChain)

With `enable_streaming()` turned on, you don't even need `stream_text()`—just pass any AI stream or chunk straight to `print()`:

```python
import ollama
from stream_cruise import enable_streaming

enable_streaming(delay=0.02, style="cyan")

stream = ollama.chat(
    model="gemma3:4b",
    messages=[
        {"role": "system", "content": "You are a helpful Python tutor."},
        {"role": "user", "content": "Explain Python generators in 2 short sentences."},
    ],
    stream=True,
)

print(stream)  # streams cleanly with zero extra lag!
```

---

## Explore Features & Documentation

| Tab | What's Inside | Link |
|---|---|---|
| **Getting Started** | Install, whole-codebase `main.py` setup, and `stream-text` CLI | [Getting Started →](https://suvi-tiwary.github.io/tools_cruise/getting-started/) |
| **Logs & Examples** | System logs & `print()`, **collapsed `x50` repeated errors**, `stream_output()`, and `stream_text()` | [Logs & Examples →](https://suvi-tiwary.github.io/tools_cruise/examples/) |
| **Different Streaming** | Event streams, async streams (`background=True`), `measure()` time & space, and `export_terminal(last=5)` | [Different Streaming →](https://suvi-tiwary.github.io/tools_cruise/streaming/) |
| **LLM Streaming** | Direct fast streaming from Ollama (`gemma3:4b`), OpenAI, Gemini, LangChain, and SSE | [LLM Streaming →](https://suvi-tiwary.github.io/tools_cruise/llm-streaming/) |

## License

[MIT](https://github.com/suvi-tiwary/tools_cruise/blob/main/LICENSE) © [Suvi Tiwary](https://github.com/suvi-tiwary)
