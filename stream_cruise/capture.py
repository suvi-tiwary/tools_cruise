"""
Automatic capture for print() output and Python system logging.

Pipeline:
    enable_streaming() -> wraps sys.stdout + attaches _StreamingLogHandler
    print() / logging  -> _StreamingWriter / _StreamingLogHandler -> stream_rich_text()
    disable_streaming() -> restores original sys.stdout, sys.stderr, and logging
"""

from __future__ import annotations

import io
import logging
import sys
import threading
from contextlib import contextmanager
from dataclasses import dataclass, field
from typing import Iterator, Optional, TextIO

from rich.console import Console
from rich.text import Text

from stream_cruise.streamer import stream_rich_text, stream_text

_LOG_LEVEL_STYLES = {
    logging.DEBUG: "dim cyan",
    logging.INFO: "bold green",
    logging.WARNING: "bold yellow",
    logging.ERROR: "bold red",
    logging.CRITICAL: "bold reverse bright_red",
}


@dataclass
class _StreamingSession:
    """Stores original stdout, stderr, and logging state so it can be restored cleanly."""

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


def get_output_console(console: Optional[Console]) -> Console:
    """Return the caller's console, the active session's raw console, or a fresh Console."""
    if console is not None:
        return console
    if _active_session is not None:
        return _active_session.console
    return Console()


class _StreamingWriter(io.TextIOBase):
    """Wraps sys.stdout or sys.stderr so ordinary print() calls stream automatically."""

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
    """Logging handler that colors log levels and streams records character-by-character."""

    def __init__(self, console: Console, delay: float, chunk_size: int = 1) -> None:
        super().__init__()
        self._console = console
        self._delay = delay
        self._chunk_size = chunk_size

    def emit(self, record: logging.LogRecord) -> None:
        try:
            level_style = _LOG_LEVEL_STYLES.get(record.levelno, "bold white")
            message = self.format(record) if self.formatter else record.getMessage()
            if record.exc_info and not (self.formatter and self.exc_text):
                message = (
                    f"{message}\n{logging.Formatter().formatException(record.exc_info)}"
                )

            rich_line = Text.assemble(
                (f"[{record.levelname}]", level_style),
                (" ", ""),
                (f"{record.name}: ", "dim cyan"),
                (message, ""),
            )
            stream_rich_text(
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
            # Detach existing console StreamHandlers so log lines don't print twice.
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
    """Restore normal ``sys.stdout``, ``sys.stderr``, and ``logging`` handlers."""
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
    """Context manager that streams all ``print()`` and system logs inside a ``with`` block."""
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
