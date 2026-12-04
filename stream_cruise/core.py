"""
Core functions for character-by-character terminal streaming and global log capture.
"""

from __future__ import annotations

import argparse
import io
import logging
import sys
import threading
import time
from contextlib import contextmanager
from dataclasses import dataclass, field
from typing import Iterator, Optional, TextIO

from rich.console import Console
from rich.errors import MarkupError
from rich.panel import Panel
from rich.prompt import Prompt
from rich.style import Style
from rich.text import Text

_LOG_LEVEL_STYLES = {
    logging.DEBUG: "dim cyan",
    logging.INFO: "bold green",
    logging.WARNING: "bold yellow",
    logging.ERROR: "bold red",
    logging.CRITICAL: "bold reverse bright_red",
}


@dataclass
class _StreamingSession:
    """Tracks active stdout, stderr, and logging hooks for clean restoration."""

    console: Console
    original_stdout: TextIO
    original_stderr: TextIO
    original_log_level: int
    replaced_handlers: list[logging.Handler] = field(default_factory=list)
    added_handler: Optional[logging.Handler] = None
    capture_stdout: bool = False
    capture_stderr: bool = False


_session_lock = threading.RLock()
_active_session: Optional[_StreamingSession] = None


def is_streaming_enabled() -> bool:
    """Return True if global stdout/log streaming is currently active."""
    return _active_session is not None


def _get_output_console(console: Optional[Console]) -> Console:
    """Return the caller's console, the active session's raw console, or a fresh Console."""
    if console is not None:
        return console
    if _active_session is not None:
        return _active_session.console
    return Console()


def _supports_utf8(console: Console) -> bool:
    """Return True when the output stream supports UTF-8 characters."""
    encoding = getattr(console.file, "encoding", None) or sys.stdout.encoding or ""
    return "utf" in encoding.lower()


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


def _stream_rich_text(
    rich_text: Text,
    delay: float,
    end: str,
    console: Console,
    chunk_size: int = 1,
) -> None:
    """
    Write a Rich Text object smoothly in ``O(n)`` passes.

    Uses a single-shot fast path when ``delay == 0`` and emits ANSI escape codes
    once per styled span rather than wrapping every individual character.
    """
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

    Example:
        >>> stream_text("[bold magenta]Streaming live![/bold magenta]", delay=0.02)
    """
    if delay < 0:
        raise ValueError("delay must be non-negative")
    if chunk_size < 1:
        raise ValueError("chunk_size must be at least 1")

    target_console = _get_output_console(console)
    base_style = style or ""

    if markup:
        try:
            rich_text = Text.from_markup(text, style=base_style)
        except MarkupError:
            rich_text = Text(text, style=base_style)
    else:
        rich_text = Text(text, style=base_style)

    _stream_rich_text(
        rich_text,
        delay=delay,
        end=end,
        console=target_console,
        chunk_size=chunk_size,
    )


class _StreamingWriter(io.TextIOBase):
    """Wraps sys.stdout/sys.stderr so ordinary print() calls stream automatically."""

    def __init__(
        self,
        target: TextIO,
        console: Console,
        delay: float,
        style: Optional[str],
        markup: bool,
        chunk_size: int,
    ) -> None:
        self._target = target
        self._console = console
        self._delay = delay
        self._style = style
        self._markup = markup
        self._chunk_size = chunk_size
        self._guard = threading.local()

    @property
    def encoding(self) -> str:
        return getattr(self._target, "encoding", "utf-8")

    def isatty(self) -> bool:
        return bool(getattr(self._target, "isatty", lambda: False)())

    def writable(self) -> bool:
        return True

    def flush(self) -> None:
        self._target.flush()

    def write(self, s: str) -> int:
        if not s:
            return 0
        if getattr(self._guard, "active", False):
            self._target.write(s)
            self._target.flush()
            return len(s)

        self._guard.active = True
        try:
            stream_text(
                s,
                delay=self._delay,
                style=self._style,
                markup=self._markup,
                end="",
                chunk_size=self._chunk_size,
                console=self._console,
            )
        finally:
            self._guard.active = False
        return len(s)

    def __getattr__(self, name: str):
        return getattr(self._target, name)


class _StreamingLogHandler(logging.Handler):
    """Python logging handler that streams system log records with Rich colors."""

    def __init__(self, console: Console, delay: float, chunk_size: int = 1) -> None:
        super().__init__()
        self._console = console
        self._delay = delay
        self._chunk_size = chunk_size

    def emit(self, record: logging.LogRecord) -> None:
        try:
            level_style = _LOG_LEVEL_STYLES.get(record.levelno, "bold white")
            message = self.format(record) if self.formatter else record.getMessage()
            if record.exc_info and not (self.formatter and record.exc_text):
                message = (
                    f"{message}\n{logging.Formatter().formatException(record.exc_info)}"
                )

            rich_line = Text.assemble(
                (f"[{record.levelname}]", level_style),
                (" ", ""),
                (f"{record.name}: ", "dim cyan"),
                (message, ""),
            )
            _stream_rich_text(
                rich_line,
                delay=self._delay,
                end="\n",
                console=self._console,
                chunk_size=self._chunk_size,
            )
        except Exception:
            self.handleError(record)


def enable_streaming(
    delay: float = 0.02,
    style: Optional[str] = None,
    *,
    capture_stdout: bool = True,
    capture_stderr: bool = False,
    capture_logs: bool = True,
    log_level: int = logging.INFO,
    markup: bool = False,
    chunk_size: int = 1,
) -> None:
    """
    Enable automatic character-by-character streaming for all print() and system logs.

    Call this once at startup so the rest of your app does not need to replace
    ``print()`` or ``logging`` calls with ``stream_text()``.

    Args:
        delay: Pause in seconds between streamed chunks (must be 0 or greater).
        style: Optional base Rich style for captured ``print()`` output.
        capture_stdout: If True, wrap ``sys.stdout`` so ``print()`` streams automatically.
        capture_stderr: If True, also wrap ``sys.stderr`` (off by default).
        capture_logs: If True, stream Python ``logging`` records with color-coded levels.
        log_level: Minimum logging level to display when ``capture_logs`` is True.
        markup: If True, parse Rich markup inside ``print()`` output (default False so
            brackets like ``[0]`` or ``[INFO]`` in ordinary output print safely).
        chunk_size: Characters per tick (default 1; raise to 2-4 for fast bulk logs).
    """
    global _active_session
    if delay < 0:
        raise ValueError("delay must be non-negative")
    if chunk_size < 1:
        raise ValueError("chunk_size must be at least 1")

    with _session_lock:
        if _active_session is not None:
            disable_streaming()

        original_stdout = sys.stdout
        original_stderr = sys.stderr
        raw_console = Console(file=original_stdout)

        root_logger = logging.getLogger()
        original_log_level = root_logger.level
        replaced_handlers: list[logging.Handler] = []
        added_handler: Optional[logging.Handler] = None

        if capture_logs:
            # Temporarily detach existing console StreamHandlers to avoid duplicate log lines.
            for handler in list(root_logger.handlers):
                if isinstance(handler, logging.StreamHandler) and not isinstance(
                    handler, logging.FileHandler
                ):
                    root_logger.removeHandler(handler)
                    replaced_handlers.append(handler)

            if root_logger.level == logging.NOTSET or root_logger.level > log_level:
                root_logger.setLevel(log_level)

            added_handler = _StreamingLogHandler(
                console=raw_console,
                delay=delay,
                chunk_size=chunk_size,
            )
            added_handler.setLevel(log_level)
            root_logger.addHandler(added_handler)

        if capture_stdout:
            sys.stdout = _StreamingWriter(
                target=original_stdout,
                console=raw_console,
                delay=delay,
                style=style,
                markup=markup,
                chunk_size=chunk_size,
            )

        if capture_stderr:
            sys.stderr = _StreamingWriter(
                target=original_stderr,
                console=Console(file=original_stderr),
                delay=delay,
                style="red",
                markup=markup,
                chunk_size=chunk_size,
            )

        _active_session = _StreamingSession(
            console=raw_console,
            original_stdout=original_stdout,
            original_stderr=original_stderr,
            original_log_level=original_log_level,
            replaced_handlers=replaced_handlers,
            added_handler=added_handler,
            capture_stdout=capture_stdout,
            capture_stderr=capture_stderr,
        )


def disable_streaming() -> None:
    """
    Restore normal ``sys.stdout``, ``sys.stderr``, and ``logging`` after ``enable_streaming()``.
    """
    global _active_session
    with _session_lock:
        if _active_session is None:
            return

        session = _active_session
        _active_session = None

        if session.capture_stdout:
            sys.stdout = session.original_stdout
        if session.capture_stderr:
            sys.stderr = session.original_stderr

        root_logger = logging.getLogger()
        if session.added_handler is not None:
            root_logger.removeHandler(session.added_handler)
        for handler in session.replaced_handlers:
            root_logger.addHandler(handler)
        root_logger.setLevel(session.original_log_level)


@contextmanager
def stream_output(
    delay: float = 0.02,
    style: Optional[str] = None,
    *,
    capture_stdout: bool = True,
    capture_stderr: bool = False,
    capture_logs: bool = True,
    log_level: int = logging.INFO,
    markup: bool = False,
    chunk_size: int = 1,
) -> Iterator[None]:
    """
    Context manager that streams all ``print()`` output and system logs inside a ``with`` block.

    Example:
        >>> with stream_output(delay=0.01):
        ...     print("Every print here streams!")
    """
    enable_streaming(
        delay=delay,
        style=style,
        capture_stdout=capture_stdout,
        capture_stderr=capture_stderr,
        capture_logs=capture_logs,
        log_level=log_level,
        markup=markup,
        chunk_size=chunk_size,
    )
    try:
        yield
    finally:
        disable_streaming()


def antigravity_prompt(
    delay: float = 0.03,
    console: Optional[Console] = None,
) -> str:
    """
    Run an interactive CLI greeting that asks for the user's name and streams a blast-off message.

    Args:
        delay: Pause in seconds between each streamed character.
        console: Optional Rich ``Console`` instance for reading input and writing output.

    Returns:
        The user's entered name, or ``"Explorer"`` if left empty.
    """
    target_console = _get_output_console(console)
    use_emoji = _supports_utf8(target_console)
    rocket = "🚀 " if use_emoji else ""
    sparkles = " ✨" if use_emoji else ""

    target_console.print(
        Panel.fit(
            """[bold cyan]Welcome to Stream Cruise[/bold cyan]
[dim]Preparing terminal thrusters...[/dim]""",
            border_style="bright_blue",
        )
    )

    raw_name = Prompt.ask(
        "[bold magenta]What is your name, astronaut?[/bold magenta]",
        default="Explorer",
        console=target_console,
    )
    name = raw_name.strip() or "Explorer"

    stream_text(
        f"""
[bold green]Copy that,[/bold green] [bold underline cyan]{name}[/bold underline cyan]! [italic white]All systems are nominal.[/italic white]""",
        delay=delay,
        console=target_console,
    )
    stream_text(
        "[bold yellow]Ignition sequence start:[/bold yellow] "
        "[bold bright_yellow]3...[/bold bright_yellow] "
        "[bold dark_orange]2...[/bold dark_orange] "
        "[bold red]1...[/bold red]",
        delay=max(delay, 0.04) if delay > 0 else 0.0,
        console=target_console,
    )
    stream_text(
        f"{rocket}[bold reverse bright_red] BLAST OFF! [/bold reverse bright_red] "
        f"[bold bright_magenta]Have a stellar flight into orbit, {name}!{sparkles}[/bold bright_magenta]",
        delay=delay,
        console=target_console,
    )
    return name


def main(argv: Optional[list[str]] = None) -> int:
    """
    CLI entry point for the ``stream-cruise`` and ``stream-text`` commands.

    Pass text as an argument to stream it, or run with no arguments for ``antigravity_prompt()``.
    """
    from stream_cruise import __version__

    parser = argparse.ArgumentParser(
        prog="stream-text",
        description="Stream Rich-styled text character-by-character in the terminal.",
    )
    parser.add_argument(
        "text",
        nargs="?",
        help="Text (with optional Rich markup) to stream. Omit to run the interactive prompt.",
    )
    parser.add_argument(
        "-d",
        "--delay",
        type=float,
        default=0.03,
        help="Delay in seconds between streamed chunks (default: 0.03).",
    )
    parser.add_argument(
        "-c",
        "--chunk-size",
        type=int,
        default=1,
        help="Characters emitted per tick (default: 1).",
    )
    parser.add_argument(
        "-s",
        "--style",
        default=None,
        help="Base Rich style, e.g. 'bold cyan' or 'italic magenta'.",
    )
    parser.add_argument(
        "--no-markup",
        action="store_true",
        help="Disable Rich markup parsing and print brackets literally.",
    )
    parser.add_argument(
        "-V",
        "--version",
        action="version",
        version=f"%(prog)s {__version__}",
    )

    args = parser.parse_args(argv)

    if args.text is not None:
        stream_text(
            args.text,
            delay=args.delay,
            style=args.style,
            markup=not args.no_markup,
            chunk_size=args.chunk_size,
        )
    else:
        antigravity_prompt(delay=args.delay)

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
