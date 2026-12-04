"""
Command-line entry point for the ``stream-text`` and ``stream-cruise`` commands.
"""

from __future__ import annotations

import argparse
from typing import Optional

from stream_cruise.prompt import antigravity_prompt
from stream_cruise.streamer import stream_text


def main(argv: Optional[list[str]] = None) -> int:
    """
    Parse CLI arguments and run either ``stream_text()`` or ``antigravity_prompt()``.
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
