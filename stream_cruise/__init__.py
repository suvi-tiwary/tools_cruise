"""
stream_cruise
=============

Stream Rich-styled text, print() output, and system logs character-by-character.

Quick example (explicit call):
    from stream_cruise import stream_text, antigravity_prompt

    stream_text("[bold cyan]Hello, world![/bold cyan]", delay=0.03)
    antigravity_prompt()

Zero-integration example (streams all print() and logging output automatically):
    import logging
    from stream_cruise import enable_streaming

    enable_streaming()
    print("This print statement streams automatically!")
    logging.warning("System logs stream automatically too!")
"""

from stream_cruise.core import (
    antigravity_prompt,
    disable_streaming,
    enable_streaming,
    is_streaming_enabled,
    stream_output,
    stream_text,
)

__all__ = [
    "stream_text",
    "antigravity_prompt",
    "enable_streaming",
    "disable_streaming",
    "is_streaming_enabled",
    "stream_output",
    "__version__",
]
__version__ = "0.2.0"
