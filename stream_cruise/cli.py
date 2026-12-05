"""
Command-line entry point for the ``stream-text`` and ``stream-cruise`` commands.
"""

from __future__ import annotations

import argparse
import subprocess
import time
from typing import Optional

from stream_cruise.prompt import antigravity_prompt
from stream_cruise.share import export_terminal, record_turn
from stream_cruise.streamer import stream_text


def _run_and_capture(command: str, delay: float) -> int:
    """Run any shell command, stream/display its output, and save it to session history."""
    started = time.perf_counter()
    result = subprocess.run(
        command,
        shell=True,
        capture_output=True,
        text=True,
    )
    elapsed_ms = (time.perf_counter() - started) * 1000.0
    combined = (result.stdout or "") + (result.stderr or "")
    status = "ok" if result.returncode == 0 else "error"

    if combined:
        stream_text(combined.rstrip("\n"), delay=delay, markup=False)

    record_turn(
        command,
        combined,
        status=status,
        duration_ms=elapsed_ms,
    )
    return result.returncode


def main(argv: Optional[list[str]] = None) -> int:
    """
    Parse CLI arguments and run ``stream_text()``, ``antigravity_prompt()``,
    ``--capture``, or ``--share``.
    """
    from stream_cruise import __version__

    parser = argparse.ArgumentParser(
        prog="stream-text",
        description="Stream Rich-styled text, logs, and export shareable terminal reports.",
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
        "--capture",
        metavar="COMMAND",
        help="Run a command, stream its output, and save it to terminal history.",
    )
    parser.add_argument(
        "--share",
        nargs="?",
        const=5,
        type=int,
        metavar="N",
        help="Export the previous N terminal runs (default: 5) into a clean Markdown doc.",
    )
    parser.add_argument(
        "--out",
        default="TERMINAL_REPORT.md",
        help="Output Markdown file for --share (default: TERMINAL_REPORT.md).",
    )
    parser.add_argument(
        "-V",
        "--version",
        action="version",
        version=f"%(prog)s {__version__}",
    )

    args = parser.parse_args(argv)

    if args.capture is not None:
        return _run_and_capture(args.capture, delay=args.delay)

    if args.share is not None:
        export_terminal(last=args.share, output_file=args.out)
        stream_text(
            f"[bold green]✓ Saved last {args.share} terminal runs to[/bold green] "
            f"[bold cyan]{args.out}[/bold cyan]",
            delay=0,
        )
        return 0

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
