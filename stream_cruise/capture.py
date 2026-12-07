"""
Automatic capture for print() output and Python system logging (sync & async-safe).

Pipeline:
    enable_streaming() -> wraps sys.stdout + attaches _StreamingLogHandler
    print() / logging  -> _RepeatTracker (collapses duplicate errors as bold red xN)
                       -> direct stream or background event queue -> stream_rich_text()
                       -> appends clean text to session transcript for shareable reports
    disable_streaming() -> flushes repeat summaries, saves run to history, restores stdout
"""

from __future__ import annotations

import atexit
import builtins
import io
import logging
import queue
import sys
import threading
import time
from contextlib import contextmanager
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Callable, Iterator, Optional, TextIO

from rich.console import Console
from rich.text import Text

from stream_cruise.share import infer_user_command, record_turn
from stream_cruise.streamer import (
    adaptive_delay,
    extract_event_text,
    is_live_stream,
    is_llm_chunk,
    parse_rich_text,
    stream_rich_text,
    stream_text,
)

_LOG_LEVEL_STYLES = {
    logging.DEBUG: "dim cyan",
    logging.INFO: "bold green",
    logging.WARNING: "bold yellow",
    logging.ERROR: "bold red",
    logging.CRITICAL: "bold reverse bright_red",
}

_ERROR_KEYWORDS = ("error", "exception", "traceback", "failed", "fatal", "critical")
_QUEUE_STOP = object()


def _looks_like_error_text(text: str) -> bool:
    """Return True if a plain print() line looks like an error message."""
    lowered = text.lower()
    return any(keyword in lowered for keyword in _ERROR_KEYWORDS)


class _RepeatTracker:
    """Collapse consecutive identical error lines into a bold-red ``xN`` counter."""

    def __init__(
        self,
        console: Console,
        enabled: bool = True,
        transcript: Optional[list[str]] = None,
    ) -> None:
        self._console = console
        self._enabled = enabled
        self._transcript = transcript
        self._last_key: Optional[str] = None
        self._last_rich: Optional[Text] = None
        self._count = 0

    def _supports_in_place(self) -> bool:
        return bool(
            self._console.is_terminal
            and getattr(self._console.file, "isatty", lambda: False)()
            and not self._console.legacy_windows
        )

    def _record_line(self, text: str) -> None:
        if self._transcript is not None:
            self._transcript.append(text)

    def _write_summary_line(self) -> None:
        if self._count <= 1 or self._last_rich is None:
            return
        summary_text = f"x{self._count} (repeated: {self._last_key})\n"
        self._record_line(summary_text)
        if self._supports_in_place():
            # Already updated live in-place on the terminal.
            return
        summary = Text.assemble(
            (f"x{self._count} ", "bold red"),
            (f"(repeated: {self._last_key})", "red"),
        )
        stream_rich_text(summary, delay=0, end="\n", console=self._console)

    def handle(
        self,
        key: Optional[str],
        rich_line: Text,
    ) -> tuple[bool, Optional[Text]]:
        """
        Check if an error line repeats the previous one.

        Returns ``(should_stream_now, updated_live_line_or_none)``.
        """
        if not self._enabled or key is None:
            self.flush()
            return True, None

        if key == self._last_key:
            self._count += 1
            if self._supports_in_place() and self._last_rich is not None:
                updated = Text.assemble(
                    self._last_rich,
                    (" ", ""),
                    (f"x{self._count}", "bold red"),
                )
                return False, updated
            return False, None

        self.flush()
        self._last_key = key
        self._last_rich = rich_line.copy()
        self._count = 1
        return True, None

    def flush(self) -> None:
        """Emit any pending repeat badge when a streak ends or streaming stops."""
        if self._count > 1:
            self._write_summary_line()
        self._last_key = None
        self._last_rich = None
        self._count = 0


@dataclass
class _StreamingSession:
    """Stores original stdout, stderr, print, logging, repeat tracker, and transcript state."""

    console: Console
    original_stdout: TextIO
    original_stderr: TextIO
    original_print: Callable[..., None]
    original_log_level: int
    repeat_tracker: _RepeatTracker
    user_label: str
    started_at: float
    transcript: list[str] = field(default_factory=list)
    record_history: bool = True
    history_file: Optional[Path] = None
    replaced_handlers: list[logging.Handler] = field(default_factory=list)
    added_handler: Optional[logging.Handler] = None
    capture_stdout: bool = False
    capture_stderr: bool = False
    event_queue: Optional[queue.Queue[object]] = None
    worker: Optional[threading.Thread] = None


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


def _stream_item(
    rich_text: Text,
    delay: float,
    end: str,
    console: Console,
    chunk_size: int,
    repeat_key: Optional[str],
    tracker: Optional[_RepeatTracker],
    transcript: Optional[list[str]],
) -> None:
    """Process repeat collapsing, record plain text, and render to the console."""
    if tracker is not None:
        should_stream, in_place_line = tracker.handle(repeat_key, rich_text)
        if not should_stream:
            if in_place_line is not None:
                console.file.write("\x1b[1A\r\x1b[2K")
                console.print(in_place_line, end="\n", highlight=False, soft_wrap=True)
                console.file.flush()
            return

    if transcript is not None:
        transcript.append(rich_text.plain + end)

    stream_rich_text(
        rich_text,
        delay=delay,
        end=end,
        console=console,
        chunk_size=chunk_size,
    )


def _emit_or_enqueue(
    rich_text: Text,
    delay: float,
    end: str,
    console: Console,
    chunk_size: int,
    event_queue: Optional[queue.Queue[object]],
    repeat_key: Optional[str] = None,
    tracker: Optional[_RepeatTracker] = None,
    transcript: Optional[list[str]] = None,
) -> None:
    """Either enqueue to the background event worker or stream immediately."""
    if event_queue is not None:
        event_queue.put(
            (rich_text, delay, end, console, chunk_size, repeat_key, tracker, transcript)
        )
        return
    _stream_item(rich_text, delay, end, console, chunk_size, repeat_key, tracker, transcript)


def _queue_worker(event_queue: queue.Queue[object], tracker: _RepeatTracker) -> None:
    """Drain queued print/log events asynchronously with adaptive catch-up speed."""
    while True:
        item = event_queue.get()
        try:
            if item is _QUEUE_STOP:
                tracker.flush()
                return
            rich_text, delay, end, console, chunk_size, repeat_key, item_tracker, transcript = item  # type: ignore[misc]
            effective_delay = adaptive_delay(delay, event_queue.qsize(), len(rich_text.plain))
            _stream_item(
                rich_text,
                effective_delay,
                end,
                console,
                chunk_size,
                repeat_key,
                item_tracker,
                transcript,
            )
        finally:
            event_queue.task_done()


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
        event_queue: Optional[queue.Queue[object]] = None,
        repeat_tracker: Optional[_RepeatTracker] = None,
        transcript: Optional[list[str]] = None,
        force_error: bool = False,
    ) -> None:
        self._target = target
        self._console = console
        self._delay = delay
        self._style = style
        self._markup = markup
        self._chunk_size = chunk_size
        self._event_queue = event_queue
        self._repeat_tracker = repeat_tracker
        self._transcript = transcript
        self._force_error = force_error
        self._guard = threading.local()
        self._suppress_next_newline = False
        self._pending_error_newline = False
        self._last_error_key: Optional[str] = None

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
            if self._suppress_next_newline and s in ("\n", "\r\n"):
                self._suppress_next_newline = False
                return len(s)
            self._suppress_next_newline = False

            if self._pending_error_newline and s in ("\n", "\r\n"):
                self._pending_error_newline = False
                _emit_or_enqueue(
                    parse_rich_text(s),
                    delay=0,
                    end="",
                    console=self._console,
                    chunk_size=1,
                    event_queue=self._event_queue,
                    repeat_key=None,
                    tracker=None,
                    transcript=self._transcript,
                )
                return len(s)
            self._pending_error_newline = False

            stripped = s.strip()
            is_error = self._force_error or (bool(stripped) and _looks_like_error_text(stripped))
            repeat_key = stripped if is_error else None

            if (
                repeat_key is not None
                and self._repeat_tracker is not None
                and self._repeat_tracker._enabled
            ):
                if repeat_key == self._last_error_key and not s.endswith("\n"):
                    self._suppress_next_newline = True
                else:
                    self._last_error_key = repeat_key
                    if not s.endswith("\n"):
                        self._pending_error_newline = True
            else:
                self._last_error_key = None

            effective_style = "bold red" if (is_error and self._style is None) else self._style
            rich_text = parse_rich_text(s, style=effective_style, markup=self._markup)
            _emit_or_enqueue(
                rich_text,
                delay=self._delay,
                end="",
                console=self._console,
                chunk_size=self._chunk_size,
                event_queue=self._event_queue,
                repeat_key=repeat_key,
                tracker=self._repeat_tracker,
                transcript=self._transcript,
            )
        finally:
            self._guard.active = False
        return len(s)

    def __getattr__(self, name: str):
        return getattr(self._target, name)


class _StreamingLogHandler(logging.Handler):
    """Logging handler that colors log levels and collapses repeated errors."""

    def __init__(
        self,
        console: Console,
        delay: float,
        chunk_size: int = 1,
        event_queue: Optional[queue.Queue[object]] = None,
        repeat_tracker: Optional[_RepeatTracker] = None,
        transcript: Optional[list[str]] = None,
    ) -> None:
        super().__init__()
        self._console = console
        self._delay = delay
        self._chunk_size = chunk_size
        self._event_queue = event_queue
        self._repeat_tracker = repeat_tracker
        self._transcript = transcript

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
                (message, "red" if record.levelno >= logging.ERROR else ""),
            )
            repeat_key = (
                f"[{record.levelname}] {record.name}: {message}"
                if record.levelno >= logging.ERROR
                else None
            )
            _emit_or_enqueue(
                rich_line,
                delay=self._delay,
                end="\n",
                console=self._console,
                chunk_size=self._chunk_size,
                event_queue=self._event_queue,
                repeat_key=repeat_key,
                tracker=self._repeat_tracker,
                transcript=self._transcript,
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
    background: bool = False,
    dedupe_errors: bool = True,
    record_history: bool = True,
    label: Optional[str] = None,
    history_file: Optional[Path] = None,
) -> None:
    """
    Enable automatic character-by-character streaming for all print() and system logs.

    Consecutive repeated errors collapse automatically with a bold-red ``xN`` counter.
    Each session is also saved cleanly so ``export_terminal(last=5)`` can generate a
    shareable Markdown report for AI/GPT or teammates.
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
        original_print = builtins.print
        raw_console = Console(file=original_stdout)
        transcript: list[str] = []
        repeat_tracker = _RepeatTracker(
            console=raw_console,
            enabled=dedupe_errors,
            transcript=transcript,
        )

        event_queue: Optional[queue.Queue[object]] = None
        worker: Optional[threading.Thread] = None
        if background:
            event_queue = queue.Queue()
            worker = threading.Thread(
                target=_queue_worker,
                args=(event_queue, repeat_tracker),
                daemon=True,
                name="stream-cruise-events",
            )
            worker.start()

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
                event_queue=event_queue,
                repeat_tracker=repeat_tracker,
                transcript=transcript,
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
                event_queue=event_queue,
                repeat_tracker=repeat_tracker,
                transcript=transcript,
            )

            def _smart_print(*args: Any, sep: str = " ", end: str = "\n", file: Optional[TextIO] = None, flush: bool = False) -> None:
                if file is None and len(args) == 1:
                    arg = args[0]
                    if is_live_stream(arg):
                        def _recorded_items():
                            for item in arg:
                                chunk = extract_event_text(item)
                                if chunk:
                                    transcript.append(chunk)
                                    yield chunk

                        stream_text(
                            _recorded_items(),
                            delay=delay,
                            style=style,
                            markup=markup,
                            end=end,
                            chunk_size=chunk_size,
                            console=raw_console,
                        )
                        if end:
                            transcript.append(end)
                        return
                    if is_llm_chunk(arg):
                        extracted = extract_event_text(arg)
                        if not extracted and end == "":
                            return
                        original_print(extracted, end=end, flush=flush)
                        return
                original_print(*args, sep=sep, end=end, file=file, flush=flush)

            builtins.print = _smart_print  # type: ignore[assignment]

        if capture_stderr:
            sys.stderr = _StreamingWriter(
                target=original_stderr,
                console=Console(file=original_stderr),
                delay=delay,
                style="bold red",
                markup=markup,
                chunk_size=chunk_size,
                event_queue=event_queue,
                repeat_tracker=repeat_tracker,
                transcript=transcript,
                force_error=True,
            )

        _active_session = _StreamingSession(
            console=raw_console,
            original_stdout=original_stdout,
            original_stderr=original_stderr,
            original_print=original_print,
            original_log_level=original_log_level,
            repeat_tracker=repeat_tracker,
            user_label=infer_user_command(label),
            started_at=time.perf_counter(),
            transcript=transcript,
            record_history=record_history,
            history_file=history_file,
            replaced_handlers=replaced_handlers,
            added_handler=added_handler,
            capture_stdout=capture_stdout,
            capture_stderr=capture_stderr,
            event_queue=event_queue,
            worker=worker,
        )


def disable_streaming() -> None:
    """Flush repeat summaries, save session history, and restore stdout/logging."""
    global _active_session
    with _session_lock:
        if _active_session is None:
            return

        session = _active_session
        _active_session = None

        if session.capture_stdout:
            builtins.print = session.original_print
            sys.stdout = session.original_stdout
        if session.capture_stderr:
            sys.stderr = session.original_stderr

        root_logger = logging.getLogger()
        if session.added_handler is not None:
            root_logger.removeHandler(session.added_handler)
        for handler in session.replaced_handlers:
            root_logger.addHandler(handler)
        root_logger.setLevel(session.original_log_level)

        if session.event_queue is not None and session.worker is not None:
            session.event_queue.put(_QUEUE_STOP)
            session.worker.join(timeout=10.0)
        else:
            session.repeat_tracker.flush()

        if session.record_history and session.transcript:
            elapsed_ms = (time.perf_counter() - session.started_at) * 1000.0
            record_turn(
                session.user_label,
                "".join(session.transcript),
                status="ok",
                duration_ms=elapsed_ms,
                history_file=session.history_file,
            )


atexit.register(disable_streaming)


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
    background: bool = False,
    dedupe_errors: bool = True,
    record_history: bool = True,
    label: Optional[str] = None,
    history_file: Optional[Path] = None,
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
        background=background,
        dedupe_errors=dedupe_errors,
        record_history=record_history,
        label=label,
        history_file=history_file,
    )
    try:
        yield
    finally:
        disable_streaming()
