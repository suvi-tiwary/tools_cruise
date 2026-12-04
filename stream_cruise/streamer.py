"""
Text and Rich-style streaming utilities.

Pipeline:
    raw string -> _parse_rich_text() -> stream_rich_text() -> terminal output
"""

from __future__ import annotations

import time
from typing import Optional

from rich.console import Console
from rich.errors import MarkupError
from rich.style import Style
from rich.text import Text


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


def stream_text(
    text: str,
    delay: float = 0.03,
    style: Optional[str] = None,
    *,
    markup: bool = True,
    end: str = "\n",
    chunk_size: int = 1,
    console: Optional[Console] = None,
) -> None:
    """
    Stream text character-by-character in the terminal using Rich colors and fonts.

    Args:
        text: The text to print. Supports Rich markup like ``[bold cyan]hi[/bold cyan]``.
        delay: Pause in seconds between streamed chunks (must be 0 or greater).
        style: Optional base Rich style applied to the whole message (e.g. ``"italic green"``).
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
    rich_text = parse_rich_text(text, style=style, markup=markup)
    stream_rich_text(
        rich_text,
        delay=delay,
        end=end,
        console=target_console,
        chunk_size=chunk_size,
    )
