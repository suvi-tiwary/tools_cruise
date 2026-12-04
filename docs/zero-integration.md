# Zero-Integration System Logs & `print()`

Most terminal streaming helpers force you to replace every `print()` and `logger.info()` call across your project. **`stream-cruise` solves this with a single global hook.**

## Global Mode (`enable_streaming` / `disable_streaming`)

```python
import logging
from stream_cruise import disable_streaming, enable_streaming, is_streaming_enabled

enable_streaming(
    delay=0.02,
    chunk_size=1,
    log_level=logging.INFO,
)

print("Streaming is active:", is_streaming_enabled())
logging.info("Worker pool initialized")
logging.error("Upstream timeout on shard [2]")

# Optional: restore standard stdout and logging handlers later
disable_streaming()
```

## Scoped Mode (`with stream_output():`)

Prefer to limit streaming to one section of your script? Use the context manager:

```python
import logging
from stream_cruise import stream_output

print("This prints normally (instant).")

with stream_output(delay=0.015, chunk_size=2):
    print("Everything inside this block streams!")
    logging.warning("System warning inside block")

print("Back to normal stdout.")
```

## Why It Is Safe on Real-World Logs

- **No `MarkupError` crashes:** Captured `print()` output defaults to `markup=False`, and `logging` uses Rich `Text.assemble()`, so brackets like `[0]`, `[INFO]`, or `[/tmp/path]` never break your app.
- **No duplicate log lines:** Existing console `StreamHandler`s on the root logger are temporarily detached while streaming is active and cleanly restored by `disable_streaming()`.
- **Optional `stderr` capture:** Pass `capture_stderr=True` to also stream `sys.stderr.write(...)` in red.
