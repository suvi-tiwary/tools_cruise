"""Test real LLM chunk formats (OpenAI, Gemini, Ollama, LangChain, SSE) and adaptive speed."""

import asyncio
import io
import time
from types import SimpleNamespace

from rich.console import Console

from stream_cruise import enable_streaming, disable_streaming, stream_text


def fake_openai_stream():
    """Simulates OpenAI ChatCompletionChunk objects (including empty None deltas)."""
    yield SimpleNamespace(choices=[SimpleNamespace(delta=SimpleNamespace(content=None))])
    for token in ["Hello", " from", " OpenAI", "!"]:
        time.sleep(0.01)
        yield SimpleNamespace(choices=[SimpleNamespace(delta=SimpleNamespace(content=token))])
    yield SimpleNamespace(choices=[SimpleNamespace(delta=SimpleNamespace(content=None))])


def fake_gemini_stream():
    """Simulates Gemini GenerateContentResponse objects (.text)."""
    for token in ["Gemini ", "streams ", "fast!"]:
        yield SimpleNamespace(text=token)


def fake_ollama_stream():
    """Simulates Ollama nested dicts + done sentinel."""
    for word in ["Ollama ", "nested ", "dict!"]:
        yield {"message": {"role": "assistant", "content": word}}
    yield {"done": True}


def fake_sse_stream():
    """Simulates raw SSE bytes/lines from a streaming API."""
    yield b'data: {"choices": [{"delta": {"content": "SSE "}}]}'
    yield 'data: {"choices": [{"delta": {"content": "works!"}}]}'
    yield "data: [DONE]"


async def fake_async_burst_llm():
    """Simulates a fast async LLM yielding 30 tokens."""
    for i in range(30):
        await asyncio.sleep(0.002)
        yield SimpleNamespace(content=f"t{i} ")


def run_llm_tests():
    buf = io.StringIO()
    con = Console(file=buf, force_terminal=False, color_system=None)

    stream_text(fake_openai_stream(), delay=0.01, console=con)
    stream_text(fake_gemini_stream(), delay=0.01, console=con)
    stream_text(fake_ollama_stream(), delay=0.01, console=con)
    stream_text(fake_sse_stream(), delay=0.01, console=con)

    output = buf.getvalue()
    assert "Hello from OpenAI!" in output
    assert "Gemini streams fast!" in output
    assert "Ollama nested dict!" in output
    assert "SSE works!" in output
    assert "None" not in output

    # Verify adaptive speed keeps a 30-token burst fast (no huge added lag)
    async_buf = io.StringIO()
    async_con = Console(file=async_buf, force_terminal=False, color_system=None)
    started = time.perf_counter()
    asyncio.run(stream_text(fake_async_burst_llm(), delay=0.03, console=async_con))
    elapsed = time.perf_counter() - started
    assert "t0 " in async_buf.getvalue() and "t29 " in async_buf.getvalue()
    assert elapsed < 1.5, f"Adaptive streaming took too long: {elapsed:.2f}s"

    # Verify background=True print loop stays non-blocking & catches up cleanly
    enable_streaming(delay=0.02, background=True)
    for token in ["Streaming ", "via ", "print() ", "loop!"]:
        print(token, end="", flush=True)
    print()
    disable_streaming()

    print(f"All LLM streaming checks passed (30-token async burst in {elapsed:.2f}s)!")


if __name__ == "__main__":
    run_llm_tests()
