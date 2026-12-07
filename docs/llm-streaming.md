# LLM Streaming

## Why Use It for AI / LLMs?

When an AI model (like **Ollama**, **OpenAI**, or **Gemini**) sends a reply bit by bit, two common problems happen:

1. **Messy data:** Different AI tools send words wrapped inside objects or nested dictionaries (`{"message": {"content": "Hi"}}`), not plain strings.
2. **Extra lag:** Printing characters slowly one-by-one can pause your code and make the AI feel even slower.

**`stream-cruise` solves both automatically:**
- It pulls the real text out of **Ollama**, **OpenAI**, **Gemini**, **Anthropic**, **LangChain**, and **SSE** chunks for you.
- It fetches upcoming AI tokens in the background and speeds up automatically if tokens arrive in a burst, so it never slows down your model.

---

## 1. Stream Directly from Local Ollama (`gemma3:4b`)

Pass your Ollama stream straight into `stream_text()`—no extra adapter code needed:

```python
import json
import urllib.request
from stream_cruise import stream_text

def ollama_stream(prompt, model="gemma3:4b"):
    body = json.dumps({
        "model": model,
        "messages": [{"role": "user", "content": prompt}],
        "stream": True,
    }).encode("utf-8")

    req = urllib.request.Request(
        "http://127.0.0.1:11434/api/chat",
        data=body,
        headers={"Content-Type": "application/json"},
    )
    with urllib.request.urlopen(req) as res:
        for line in res:
            yield json.loads(line)

stream_text(ollama_stream("Explain Python generators in 2 sentences."), delay=0.02, style="cyan")
```

<div class="sc-output-wrap" data-delay="22" data-stream="[cyan]Python generators are special functions that produce values one at a time using yield instead of storing everything in memory.[/cyan]">
  <div class="sc-output-bar">
    <div class="sc-output-dots">
      <span class="sc-dot sc-dot-red"></span>
      <span class="sc-dot sc-dot-amber"></span>
      <span class="sc-dot sc-dot-green"></span>
      <span>Ollama Output (gemma3:4b)</span>
    </div>
    <button type="button" class="sc-replay-btn">Replay</button>
  </div>
  <div class="sc-output-screen"></div>
</div>

---

## 2. Works with OpenAI, Gemini & LangChain Too

Pass the response stream from any AI SDK directly to `stream_text()`:

```python
from stream_cruise import stream_text

# OpenAI / Gemini / LangChain / SSE streams all work the same way:
stream_text(llm_stream, delay=0.02, style="cyan")
```

---

## 3. Using `print()` Inside an AI Token Loop

If your code already prints tokens in a `for` loop, turn on `background=True` so printing never blocks your AI loop:

```python
from stream_cruise import enable_streaming

enable_streaming(delay=0.02, background=True, style="cyan")

for token in ai_tokens:
    print(token, end="", flush=True)
```
