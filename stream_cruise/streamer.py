"""
Text, event-stream, LLM-stream, and async-stream utilities powered by Rich.

Pipeline:
    str                      -> parse_rich_text() -> stream_rich_text()
    sync LLM/event stream    -> prefetch thread + adaptive queue -> stream_rich_text()
    async LLM/event stream   -> async prefetch task + adaptive queue -> _stream_async_rich_text()
"""

from __future__ import annotations

import asyncio
import json
import queue
import threading
import time
from collections.abc import AsyncIterable, Iterable, Iterator
from typing import Any, Coroutine, Optional, Union

from rich.console import Console
from rich.errors import MarkupError
from rich.style import Style
from rich.text import Text

# Prevents interleaved characters when multiple threads or async tasks write at once.
_output_lock = threading.RLock()
_STREAM_END = object()

StreamSource = Union[str, dict[str, Any], Iterable[Any], AsyncIterable[Any]]


def _extract_from_mapping(data: dict[str, Any]) -> Optional[str]:
    """Extract text from common LLM / SSE / event dictionary shapes."""
    # OpenAI / vLLM / LiteLLM JSON chunk: {"choices": [{"delta": {"content": "..."}}]}
    choices = data.get("choices")
    if isinstance(choices, list) and choices:
        first = choices[0]
        if isinstance(first, dict):
            delta = first.get("delta")
            if isinstance(delta, dict) and delta.get("content") is not None:
                return str(delta["content"])
            if first.get("text") is not None:
                return str(first["text"])

    # Standard nested or flat keys (covers Ollama {"message": {"content": ...}}, etc.)
    for key in ("delta", "message", "text", "content", "token", "response", "output", "data"):
        if key not in data:
            continue
        value = data[key]
        if value is None:
            continue
        if isinstance(value, dict):
            nested = _extract_from_mapping(value)
            if nested is not None:
                return nested
            continue
        if isinstance(value, str):
            return value
        return str(value)

    return None


def _safe_getattr(obj: Any, name: str) -> Any:
    """Safely read an attribute even if a property (e.g. empty Gemini chunk) raises."""
    try:
        return getattr(obj, name)
    except Exception:
        return None


def extract_event_text(item: Any) -> str:
    """
    Extract printable text from a string, bytes, dict, or LLM SDK chunk object.

    Supports OpenAI (``choices[0].delta.content``), Gemini (``.text``),
    Anthropic (``.delta.text``), LangChain (``.content``), Ollama dicts, and SSE lines.
    """
    if item is None:
        return ""
    if isinstance(item, str):
        if item.startswith("data: "):
            payload = item[6:].strip()
            if payload == "[DONE]":
                return ""
            if payload.startswith("{"):
                try:
                    parsed = json.loads(payload)
                    if isinstance(parsed, dict):
                        extracted = _extract_from_mapping(parsed)
                        return extracted if extracted is not None else ""
                except json.JSONDecodeError:
                    pass
        return item
    if isinstance(item, (bytes, bytearray)):
        return extract_event_text(item.decode("utf-8", errors="replace"))
    if isinstance(item, dict):
        extracted = _extract_from_mapping(item)
        return extracted if extracted is not None else ""

    # OpenAI / LiteLLM chunk objects: chunk.choices[0].delta.content
    choices = _safe_getattr(item, "choices")
    if isinstance(choices, (list, tuple)) and choices:
        first = choices[0]
        delta = _safe_getattr(first, "delta")
        if delta is not None:
            content = _safe_getattr(delta, "content")
            if content is not None:
                return str(content)
            return ""
        text_val = _safe_getattr(first, "text")
        return str(text_val) if text_val is not None else ""

    # Anthropic stream delta objects: event.delta.text / event.delta.content
    delta_obj = _safe_getattr(item, "delta")
    if delta_obj is not None:
        if isinstance(delta_obj, str):
            return delta_obj
        for attr in ("text", "content"):
            val = _safe_getattr(delta_obj, attr)
            if val is not None:
                return str(val)
        return ""

    # Gemini (.text) / LangChain (.content) / Ollama response objects (.response / .message)
    message_obj = _safe_getattr(item, "message")
    if message_obj is not None:
        msg_content = _safe_getattr(message_obj, "content")
        if msg_content is not None:
            return str(msg_content)

    for attr in ("text", "content", "response", "token"):
        val = _safe_getattr(item, attr)
        if isinstance(val, str):
            return val

    # Unknown SDK control/metadata chunk with no text payload -> skip silently
    return "" if hasattr(item, "__dict__") else str(item)


_LLM_DICT_KEYS = frozenset(("choices", "delta", "message", "response", "token"))
_LLM_ATTRS = ("choices", "delta", "message", "text", "content", "response", "token")


def is_live_stream(obj: Any) -> bool:
    """Return True if ``obj`` is a generator/iterator stream (not a list, tuple, dict, or str)."""
    return isinstance(obj, Iterator) and not isinstance(obj, (str, bytes, bytearray))


def is_llm_chunk(obj: Any) -> bool:
    """Return True if ``obj`` looks like a single LLM/event chunk dict or SDK object."""
    if isinstance(obj, dict):
        return any(key in obj for key in _LLM_DICT_KEYS)
    if isinstance(obj, (str, bytes, bytearray, int, float, bool, list, tuple, set, dict)):
        return False
    return any(_safe_getattr(obj, attr) is not None for attr in _LLM_ATTRS)


def adaptive_delay(base_delay: float, backlog: int, chunk_len: int = 1) -> float:
    """
    Scale delay dynamically so terminal streaming never falls behind a live LLM.

    - When ``backlog == 0`` (waiting on next token), keeps smooth pacing.
    - As queued chunks build up, shrinks delay down to 0 so output catches up instantly.
    """
    if base_delay <= 0 or backlog >= 6:
        return 0.0
    scaled = base_delay / (1.0 + backlog * 1.5)
    # Prevent a single multi-character token from stalling for hundreds of milliseconds.
    if chunk_len > 8:
        scaled = min(scaled, 0.06 / chunk_len)
    return scaled


def parse_rich_text(
    text: str,
    style: Optional[str] = None,
    *,
    markup: bool = True,
) -> Text:
    """Convert raw text and optional Rich markup into a styled ``Text`` object."""
    base_style = style or ""
    if not markup:
        return Text(text, style=base_style)

    try:
        return Text.from_markup(text, style=base_style)
    except MarkupError:
        # Fall back to plain styled text so brackets like [0] or [/path] never crash.
        return Text(text, style=base_style)


def _style_affixes(style: Optional[Style], console: Console) -> tuple[str, str]:
    """Compute ANSI start/reset codes once per styled span instead of per character."""
    if not style or console.color_system is None:
        return "", ""

    marker = "\0"
    rendered = style.render(marker, color_system=console._color_system)
    if marker not in rendered:
        return "", ""

    prefix, suffix = rendered.split(marker, 1)
    return prefix, suffix


def stream_rich_text(
    rich_text: Text,
    delay: float,
    end: str,
    console: Console,
    chunk_size: int = 1,
) -> None:
    """Write a Rich ``Text`` object smoothly to ``console`` in ``chunk_size`` slices."""
    if chunk_size < 1:
        raise ValueError("chunk_size must be at least 1")

    with _output_lock:
        if delay <= 0:
            console.print(rich_text, end=end, highlight=False, soft_wrap=True)
            console.file.flush()
            return

        if console.legacy_windows and console.file.isatty():
            plain_len = len(rich_text)
            for index in range(0, plain_len, chunk_size):
                chunk_slice = rich_text[index : index + chunk_size]
                console.print(chunk_slice, end="", highlight=False, soft_wrap=True)
                console.file.flush()
                time.sleep(delay)
            if end:
                console.file.write(end)
                console.file.flush()
            return

        for segment in rich_text.render(console):
            if segment.control or not segment.text:
                continue

            prefix, suffix = _style_affixes(segment.style, console)
            text = segment.text
            if prefix:
                console.file.write(prefix)
            for index in range(0, len(text), chunk_size):
                console.file.write(text[index : index + chunk_size])
                console.file.flush()
                time.sleep(delay)
            if suffix:
                console.file.write(suffix)
                console.file.flush()

        if end:
            console.file.write(end)
            console.file.flush()


async def _stream_async_rich_text(
    rich_text: Text,
    delay: float,
    end: str,
    console: Console,
    chunk_size: int,
) -> None:
    """Async counterpart of ``stream_rich_text`` using non-blocking ``asyncio.sleep``."""
    if delay <= 0 or (console.legacy_windows and console.file.isatty()):
        with _output_lock:
            console.print(rich_text, end=end, highlight=False, soft_wrap=True)
            console.file.flush()
        return

    for segment in rich_text.render(console):
        if segment.control or not segment.text:
            continue

        prefix, suffix = _style_affixes(segment.style, console)
        text = segment.text
        if prefix:
            with _output_lock:
                console.file.write(prefix)
                console.file.flush()

        for index in range(0, len(text), chunk_size):
            with _output_lock:
                console.file.write(text[index : index + chunk_size])
                console.file.flush()
            await asyncio.sleep(delay)

        if suffix:
            with _output_lock:
                console.file.write(suffix)
                console.file.flush()

    if end:
        with _output_lock:
            console.file.write(end)
            console.file.flush()


def _stream_sync_events(
    events: Iterable[Any],
    delay: float,
    style: Optional[str],
    markup: bool,
    end: str,
    chunk_size: int,
    console: Console,
    adaptive: bool,
) -> None:
    """Prefetch sync LLM/event chunks in a background thread so streaming adds zero fetch lag."""
    q: queue.Queue[object] = queue.Queue()
    errors: list[BaseException] = []

    def _producer() -> None:
        try:
            for item in events:
                chunk = extract_event_text(item)
                if chunk:
                    q.put(chunk)
        except BaseException as exc:
            errors.append(exc)
        finally:
            q.put(_STREAM_END)

    worker = threading.Thread(target=_producer, daemon=True, name="stream-cruise-prefetch")
    worker.start()

    while True:
        item = q.get()
        if item is _STREAM_END:
            break
        chunk = str(item)
        effective_delay = (
            adaptive_delay(delay, q.qsize(), len(chunk)) if adaptive else delay
        )
        rich_text = parse_rich_text(chunk, style=style, markup=markup)
        stream_rich_text(
            rich_text,
            delay=effective_delay,
            end="",
            console=console,
            chunk_size=chunk_size,
        )

    worker.join()
    if errors:
        raise errors[0]

    if end:
        with _output_lock:
            console.file.write(end)
            console.file.flush()


async def _stream_async_events(
    events: AsyncIterable[Any],
    delay: float,
    style: Optional[str],
    markup: bool,
    end: str,
    chunk_size: int,
    console: Console,
    adaptive: bool,
) -> None:
    """Prefetch async LLM/event chunks concurrently and stream with adaptive speed."""
    q: asyncio.Queue[object] = asyncio.Queue()

    async def _producer() -> None:
        try:
            async for item in events:
                chunk = extract_event_text(item)
                if chunk:
                    await q.put(chunk)
        except BaseException as exc:
            await q.put(exc)
        finally:
            await q.put(_STREAM_END)

    producer_task = asyncio.create_task(_producer())
    try:
        while True:
            item = await q.get()
            if item is _STREAM_END:
                break
            if isinstance(item, BaseException):
                raise item
            chunk = str(item)
            effective_delay = (
                adaptive_delay(delay, q.qsize(), len(chunk)) if adaptive else delay
            )
            rich_text = parse_rich_text(chunk, style=style, markup=markup)
            await _stream_async_rich_text(
                rich_text,
                delay=effective_delay,
                end="",
                console=console,
                chunk_size=chunk_size,
            )
    finally:
        await producer_task

    if end:
        with _output_lock:
            console.file.write(end)
            console.file.flush()


def stream_text(
    text: StreamSource,
    delay: float = 0.03,
    style: Optional[str] = None,
    *,
    markup: bool = True,
    end: str = "\n",
    chunk_size: int = 1,
    adaptive: bool = True,
    console: Optional[Console] = None,
) -> Optional[Coroutine[Any, Any, None]]:
    """
    Stream a string, sync LLM/event stream, or async LLM/event stream in the terminal.

    For live sync/async streams, ``stream_text()`` prefetches upcoming tokens in parallel
    and uses adaptive speed so it never slows down slow or bursty LLM responses.
    """
    if delay < 0:
        raise ValueError("delay must be non-negative")
    if chunk_size < 1:
        raise ValueError("chunk_size must be at least 1")

    from stream_cruise.capture import get_output_console

    target_console = get_output_console(console)

    if isinstance(text, AsyncIterable):
        return _stream_async_events(
            text,
            delay=delay,
            style=style,
            markup=markup,
            end=end,
            chunk_size=chunk_size,
            console=target_console,
            adaptive=adaptive,
        )

    if isinstance(text, Iterable) and not isinstance(text, (str, bytes, bytearray, dict)):
        _stream_sync_events(
            text,
            delay=delay,
            style=style,
            markup=markup,
            end=end,
            chunk_size=chunk_size,
            console=target_console,
            adaptive=adaptive,
        )
        return None

    extracted = extract_event_text(text)
    rich_text = parse_rich_text(extracted, style=style, markup=markup)
    stream_rich_text(
        rich_text,
        delay=delay,
        end=end,
        console=target_console,
        chunk_size=chunk_size,
    )
    return None
