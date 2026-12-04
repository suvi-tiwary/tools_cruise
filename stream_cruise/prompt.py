"""
Interactive CLI prompt for greeting the user and streaming a blast-off message.
"""

from __future__ import annotations

import sys
from typing import Optional

from rich.console import Console
from rich.panel import Panel
from rich.prompt import Prompt

from stream_cruise.capture import get_output_console
from stream_cruise.streamer import stream_text


def _supports_utf8(console: Console) -> bool:
    """Return True when the output stream supports UTF-8 emoji characters."""
    encoding = getattr(console.file, "encoding", None) or sys.stdout.encoding or ""
    return "utf" in encoding.lower()


def antigravity_prompt(
    delay: float = 0.03,
    console: Optional[Console] = None,
) -> str:
    """
    Ask the user for their name and stream a styled blast-off message.

    Args:
        delay: Pause in seconds between each streamed character.
        console: Optional Rich ``Console`` instance for reading input and writing output.

    Returns:
        The user's entered name, or ``"Explorer"`` if left empty.
    """
    target_console = get_output_console(console)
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
        f"\n[bold green]Copy that,[/bold green] [bold underline cyan]{name}[/bold underline cyan]! "
        "[italic white]All systems are nominal.[/italic white]",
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
