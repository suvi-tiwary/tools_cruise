"""
Interactive visual demo for stream-cruise.

Run with:
    python -m tests.demo
"""

import logging

from stream_cruise import antigravity_prompt, stream_output, stream_text


def run_demo() -> None:
    """Demonstrate explicit Rich streaming, automatic system log streaming, and the prompt."""
    banner = """[bold cyan]Testing stream-cruise:[/bold cyan]
- [italic magenta]Rich terminal colors[/italic magenta]
- [underline yellow]Bold, italic, and underline fonts[/underline yellow]
- [bold green]Smooth character-by-character streaming[/bold green]"""

    stream_text(banner, delay=0.02)

    with stream_output(delay=0.015):
        print("Ordinary print() streams automatically without changing call sites!")
        logging.info("System initialization complete")
        logging.warning("Simulated warning log streaming automatically")

    antigravity_prompt()


if __name__ == "__main__":
    run_demo()
