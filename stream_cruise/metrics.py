"""
Time and memory (space) measurement with streamed Rich output.

Works both as a ``with`` context manager and as a ``@measure(...)`` decorator:

    from stream_cruise import measure

    with measure("Two Sum DSA"):
        ...

    @measure("QuickSort")
    def quicksort(arr):
        ...
"""

from __future__ import annotations

import sys
import time
import tracemalloc
from contextlib import ContextDecorator
from typing import Optional

from rich.console import Console

from stream_cruise.capture import get_output_console, is_streaming_enabled
from stream_cruise.share import infer_user_command, record_turn
from stream_cruise.streamer import parse_rich_text, stream_text


def format_duration(seconds: float, *, ascii_only: bool = False) -> str:
    """Format elapsed seconds into a human-friendly string (us, ms, or s)."""
    if seconds < 1e-3:
        unit = "us" if ascii_only else "µs"
        return f"{seconds * 1_000_000:.1f} {unit}"
    if seconds < 1.0:
        return f"{seconds * 1_000:.2f} ms"
    return f"{seconds:.3f} s"


def format_bytes(num_bytes: int, *, signed: bool = False) -> str:
    """Format a byte count into B, KB, MB, or GB."""
    prefix = ""
    if signed:
        prefix = "+" if num_bytes > 0 else "-" if num_bytes < 0 else ""

    value = float(abs(num_bytes))
    for unit in ("B", "KB", "MB", "GB"):
        if value < 1024.0 or unit == "GB":
            if unit == "B":
                return f"{prefix}{int(value)} B"
            return f"{prefix}{value:.2f} {unit}"
        value /= 1024.0
    return f"{prefix}{value:.2f} GB"


def _supports_utf8(console: Console) -> bool:
    """Return True when the output stream supports UTF-8 symbols."""
    encoding = getattr(console.file, "encoding", None) or sys.stdout.encoding or ""
    return "utf" in encoding.lower()


class measure(ContextDecorator):
    """
    Measure execution time and memory space of any code block or function,
    and stream a styled summary to the terminal.

    Attributes available after completion:
        elapsed_seconds: Wall-clock duration in seconds.
        elapsed_ms: Wall-clock duration in milliseconds.
        peak_bytes: Peak Python memory allocated during the block.
        net_bytes: Net Python memory difference after the block finishes.
    """

    def __init__(
        self,
        label: str = "Task",
        *,
        delay: float = 0.012,
        console: Optional[Console] = None,
    ) -> None:
        if delay < 0:
            raise ValueError("delay must be non-negative")
        self.label = label
        self.delay = delay
        self._console = console

        self.elapsed_seconds: float = 0.0
        self.elapsed_ms: float = 0.0
        self.peak_bytes: int = 0
        self.net_bytes: int = 0

        self._started_tracemalloc = False
        self._start_time = 0.0
        self._start_current = 0
        self._start_peak = 0

    def __enter__(self) -> "measure":
        self._started_tracemalloc = not tracemalloc.is_tracing()
        if self._started_tracemalloc:
            tracemalloc.start()
        self._start_current, self._start_peak = tracemalloc.get_traced_memory()
        self._start_time = time.perf_counter()
        return self

    def __exit__(self, exc_type, exc_val, exc_tb) -> bool:
        self.elapsed_seconds = time.perf_counter() - self._start_time
        self.elapsed_ms = self.elapsed_seconds * 1000.0
        end_current, end_peak = tracemalloc.get_traced_memory()

        if self._started_tracemalloc:
            tracemalloc.stop()
            self.peak_bytes = end_peak
        else:
            self.peak_bytes = max(0, end_peak - self._start_current)

        self.net_bytes = end_current - self._start_current

        target_console = get_output_console(self._console)
        utf8 = _supports_utf8(target_console)
        status_icon = ("✗" if exc_type else "✓") if utf8 else ("[!]" if exc_type else "[OK]")
        status_tag = (
            f"[bold red]{status_icon} FAILED[/bold red]"
            if exc_type
            else f"[bold green]{status_icon} DONE[/bold green]"
        )

        time_str = format_duration(self.elapsed_seconds, ascii_only=not utf8)
        peak_str = format_bytes(self.peak_bytes)
        net_str = format_bytes(self.net_bytes, signed=True)

        summary = (
            f"[bold cyan]{self.label}[/bold cyan]  {status_tag}\n"
            f"  [dim]Time :[/dim] [bold yellow]{time_str}[/bold yellow]\n"
            f"  [dim]Space:[/dim] [bold magenta]{peak_str} peak[/bold magenta] "
            f"[dim](net {net_str})[/dim]"
        )
        stream_text(summary, delay=self.delay, console=target_console)
        if not is_streaming_enabled():
            record_turn(
                infer_user_command(f"measure: {self.label}"),
                parse_rich_text(summary).plain,
                status="error" if exc_type else "ok",
                duration_ms=self.elapsed_ms,
            )
        return False
