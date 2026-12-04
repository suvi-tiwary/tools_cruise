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
    """Tracks active stdout and logging hooks so disable_streaming() can restore them."""

    console: Console
    original_stdout: TextIO
    original_log_level: int
    replaced_handlers: list[logging.Handler] = field(default_factory=list)
    added_handler: Optional[logging.Handler] = None
    capture_stdout: bool = False


_session_lock = threading.RLock()
_active_session: Optional[_StreamingSession] = None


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


def _stream_rich_text(
    rich_text: Text,
    delay: float,
    end: str,
    console: Console,
) -> None:
    """Write a Rich Text object one styled character at a time."""
    for index in range(len(rich_text)):
        char_slice = rich_text[index : index + 1]
        console.print(char_slice, end="", highlight=False, soft_wrap=True)
        console.file.flush()
        if delay > 0:
            time.sleep(delay)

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
    console: Optional[Console] = None,
) -> None:
    """
    Stream text character-by-character in the terminal using Rich colors and fonts.

    Args:
        text: The text to print. Supports Rich markup like ``[bold cyan]hi[/bold cyan]``.
        delay: Pause in seconds between each character (must be 0 or greater).
        style: Optional base Rich style applied to the whole message (e.g. ``"italic green"``).
        markup: If True, interpret Rich ``[...]`` tags; if False, print brackets literally.
        end: Text printed after streaming finishes (defaults to a newline).
        console: Optional Rich ``Console`` instance (useful for custom output or tests).

    Example:
        >>> stream_text("[bold magenta]Streaming live![/bold magenta]", delay=0.02)
    """
    if delay < 0:
        raise ValueError("delay must be non-negative")

    target_console = _get_output_console(console)
    base_style = style or ""

    if markup:
        try:
            rich_text = Text.from_markup(text, style=base_style)
        except MarkupError:
            rich_text = Text(text, style=base_style)
    else:
        rich_text = Text(text, style=base_style)

    _stream_rich_text(rich_text, delay=delay, end=end, console=target_console)


class _StreamingStdout(io.TextIOBase):
    """Wraps sys.stdout so ordinary print() calls stream character-by-character."""

    def __init__(
        self,
        target: TextIO,
        console: Console,
        delay: float,
        style: Optional[str],
        markup: bool,
    ) -> None:
        self._target = target
        self._console = console
        self._delay = delay
        self._style = style
        self._markup = markup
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
                console=self._console,
            )
        finally:
            self._guard.active = False
        return len(s)

    def __getattr__(self, name: str):
        return getattr(self._target, name)


class _StreamingLogHandler(logging.Handler):
    """Python logging handler that streams system log records with Rich colors."""

    def __init__(self, console: Console, delay: float) -> None:
        super().__init__()
        self._console = console
        self._delay = delay

    def emit(self, record: logging.LogRecord) -> None:
        try:
            level_style = _LOG_LEVEL_STYLES.get(record.levelno, "bold white")
            message = self.format(record) if self.formatter else record.getMessage()
            if record.exc_info and not (self.formatter and record.exc_text):
                message = f"{message}\n{logging.Formatter().formatException(record.exc_info)}"

            rich_line = Text.assemble(
                (f"[{record.levelname}]", level_style),
                (" ", ""),
                (f"{record.name}: ", "dim cyan"),
                (message, ""),
            )
            _stream_rich_text(rich_line, delay=self._delay, end="\n", console=self._console)
        except Exception:
            self.handleError(record)


def enable_streaming(
    delay: float = 0.02,
    style: Optional[str] = None,
    *,
    capture_stdout: bool = True,
    capture_logs: bool = True,
    log_level: int = logging.INFO,
    markup: bool = False,
) -> None:
    """
    Enable automatic character-by-character streaming for all print() and system logs.

    Call this once at startup so the rest of your app does not need to replace
    ``print()`` or ``logging`` calls with ``stream_text()``.

    Args:
        delay: Pause in seconds between each streamed character.
        style: Optional base Rich style for captured ``print()`` output.
        capture_stdout: If True, wrap ``sys.stdout`` so ``print()`` streams automatically.
        capture_logs: If True, stream Python ``logging`` records with color-coded levels.
        log_level: Minimum logging level to display when ``capture_logs`` is True.
        markup: If True, parse Rich markup inside ``print()`` output (default False so
            brackets like ``[0]`` or ``[INFO]`` in ordinary output print safely).
    """
    global _active_session
    if delay < 0:
        raise ValueError("delay must be non-negative")

    with _session_lock:
        if _active_session is not None:
            disable_streaming()

        original_stdout = sys.stdout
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

            added_handler = _StreamingLogHandler(console=raw_console, delay=delay)
            added_handler.setLevel(log_level)
            root_logger.addHandler(added_handler)

        if capture_stdout:
            sys.stdout = _StreamingStdout(
                target=original_stdout,
                console=raw_console,
                delay=delay,
                style=style,
                markup=markup,
            )

        _active_session = _StreamingSession(
            console=raw_console,
            original_stdout=original_stdout,
            original_log_level=original_log_level,
            replaced_handlers=replaced_handlers,
            added_handler=added_handler,
            capture_stdout=capture_stdout,
        )


def disable_streaming() -> None:
    """
    Restore normal ``sys.stdout`` and Python ``logging`` handlers after ``enable_streaming()``.
    """
    global _active_session
    with _session_lock:
        if _active_session is None:
            return

        session = _active_session
        _active_session = None

        if session.capture_stdout:
            sys.stdout = session.original_stdout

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
    capture_logs: bool = True,
    log_level: int = logging.INFO,
    markup: bool = False,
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
        capture_logs=capture_logs,
        log_level=log_level,
        markup=markup,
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
        help="Delay in seconds between characters (default: 0.03).",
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

    args = parser.parse_args(argv)

    if args.text is not None:
        stream_text(
            args.text,
            delay=args.delay,
            style=args.style,
            markup=not args.no_markup,
        )
    else:
        antigravity_prompt(delay=args.delay)

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
