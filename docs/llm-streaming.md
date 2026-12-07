# LLM Streaming

## Why Use It for AI / LLMs?

When an AI model (like **Ollama**, **OpenAI**, or **Gemini**) sends a reply bit by bit, two common problems happen:

1. **Messy data:** Different AI tools send words wrapped inside objects or nested dictionaries (`{"message": {"content": "Hi"}}`), not plain strings.
2. **Extra lag:** Printing characters slowly one-by-one can pause your code and make the AI feel even slower.

**`stream-cruise` solves both automatically with `enable_streaming()`:**
- Put `enable_streaming()` **once** at the top of your file—then just use normal **`print(stream)`** or **`print(chunk, end="")`**.
- It pulls the real text out of **Ollama**, **OpenAI**, **Gemini**, **Anthropic**, **LangChain**, and **SSE** chunks automatically.
- It fetches upcoming AI tokens in the background and speeds up automatically if tokens arrive in a burst, so it never slows down your model.

---

## 1. Simple Ollama (`gemma3:4b`) with `enable_streaming()`

No `stream_text()` calls needed—just turn on `enable_streaming()` once and pass the stream straight to `print()`:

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

print(stream)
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

With `enable_streaming()` turned on, both `print(llm_stream)` and `for chunk in llm_stream: print(chunk, end="")` work automatically:

```python
from stream_cruise import enable_streaming

enable_streaming(delay=0.02, background=True, style="cyan")

# Either print the whole stream directly:
print(llm_stream)

# Or print each chunk inside a loop (no chunk.choices[0].delta.content needed!):
for chunk in llm_stream:
    print(chunk, end="", flush=True)
```
