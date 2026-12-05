# Event & Async Streams

## 1. Sync Event Streams (`stream_text`)

Pass any generator or iterable of strings/event dicts directly to `stream_text()`:

```python
from stream_cruise import stream_text

def events():
    yield {"message": "[bold yellow]Step 1:[/bold yellow] Connecting...\n"}
    yield {"message": "[bold green]Step 2:[/bold green] Connected!"}

stream_text(events(), delay=0.02)
```

---

## 2. Non-Blocking `print()` Inside `async def`

Use `background=True` so `print()` and `logging` inside `asyncio` tasks stream smoothly without blocking `await asyncio.sleep(...)`:

```python
import asyncio
from stream_cruise import enable_streaming

enable_streaming(delay=0.03, background=True)

async def fetch_data():
    print("Connecting to server...")
    await asyncio.sleep(1)
    print("Done!")

asyncio.run(fetch_data())
```

---

## 3. Async Event Generators (`await stream_text`)

```python
import asyncio
from stream_cruise import stream_text

async def token_stream():
    for word in ["Async ", "stream ", "works!"]:
        await asyncio.sleep(0.05)
        yield word

asyncio.run(stream_text(token_stream(), delay=0.02))
```

<div class="sc-output-wrap" data-delay="26" data-stream="[bold yellow]Step 1:[/bold yellow] Connecting...\n[bold green]Step 2:[/bold green] Connected!\n[bold cyan]Async stream works![/bold cyan]">
  <div class="sc-output-bar">
    <div class="sc-output-dots">
      <span class="sc-dot sc-dot-red"></span>
      <span class="sc-dot sc-dot-amber"></span>
      <span class="sc-dot sc-dot-green"></span>
      <span>Event &amp; Async Output</span>
    </div>
    <button type="button" class="sc-replay-btn">Replay</button>
  </div>
  <div class="sc-output-screen"></div>
</div>
