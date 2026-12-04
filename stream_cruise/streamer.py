"""
Text, event-stream, and async-stream utilities powered by Rich.

Pipeline:
    str | sync event stream  -> parse_rich_text() -> stream_rich_text()
    async event stream       -> _stream_async_events() (uses await asyncio.sleep)
"""

from __future__ import annotations

import asyncio
import threading
import time
from collections.abc import AsyncIterable, Iterable
from typing import Any, Coroutine, Optional, Union

from rich.console import Console
from rich.errors import MarkupError
from rich.style import Style
from rich.text import Text

# Prevents interleaved characters when multiple threads or async tasks write at once.
_output_lock = threading.RLock()

StreamSource = Union[str, dict[str, Any], Iterable[Any], AsyncIterable[Any]]


def extract_event_text(item: Any) -> str:
    """Extract printable text from a raw chunk or an event dictionary."""
    if isinstance(item, str):
        return item
    if isinstance(item, dict):
        for key in ("text", "message", "data", "content", "delta"):
            value = item.get(key)
            if value is not None:
                return str(value)
    return str(item)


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
        if delay == 0:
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
    if delay == 0 or (console.legacy_windows and console.file.isatty()):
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


async def _stream_async_events(
    events: AsyncIterable[Any],
    delay: float,
    style: Optional[str],
    markup: bool,
    end: str,
    chunk_size: int,
    console: Console,
) -> None:
    """Consume an async event stream and stream each event chunk without blocking."""
    async for item in events:
        chunk = extract_event_text(item)
        if not chunk:
            continue
        rich_text = parse_rich_text(chunk, style=style, markup=markup)
        await _stream_async_rich_text(
            rich_text,
            delay=delay,
            end="",
            console=console,
            chunk_size=chunk_size,
        )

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
    console: Optional[Console] = None,
) -> Optional[Coroutine[Any, Any, None]]:
    """
    Stream a string, sync event stream, or async event stream in the terminal.

    Args:
        text: A string (with optional Rich markup), a sync iterable/generator of
            text chunks or event dicts, or an async iterable/generator (``await`` it).
        delay: Pause in seconds between streamed chunks (must be 0 or greater).
        style: Optional base Rich style applied to the output (e.g. ``"italic green"``).
        markup: If True, interpret Rich ``[...]`` tags; if False, print brackets literally.
        end: Text printed after streaming finishes (defaults to a newline).
        chunk_size: Number of characters written per tick (default 1; increase for faster logs).
        console: Optional Rich ``Console`` instance (useful for custom output or tests).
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
        )

    if isinstance(text, Iterable) and not isinstance(text, (str, bytes, dict)):
        for item in text:
            chunk = extract_event_text(item)
            if not chunk:
                continue
            rich_text = parse_rich_text(chunk, style=style, markup=markup)
            stream_rich_text(
                rich_text,
                delay=delay,
                end="",
                console=target_console,
                chunk_size=chunk_size,
            )
        if end:
            with _output_lock:
                target_console.file.write(end)
                target_console.file.flush()
        return None

    rich_text = parse_rich_text(extract_event_text(text), style=style, markup=markup)
    stream_rich_text(
        rich_text,
        delay=delay,
        end=end,
        console=target_console,
        chunk_size=chunk_size,
    )
    return None
