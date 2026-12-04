"""
Compatibility re-exports for ``stream_cruise``.

Core logic is split into clean single-purpose modules:
- ``stream_cruise.streamer``: Rich text parsing and chunked terminal streaming
- ``stream_cruise.capture``: Automatic stdout/stderr and Python logging hooks
- ``stream_cruise.prompt``: Interactive ``antigravity_prompt()`` greeting
- ``stream_cruise.cli``: Command-line entry point (``stream-text`` / ``stream-cruise``)
"""

from stream_cruise.capture import (
    disable_streaming,
    enable_streaming,
    is_streaming_enabled,
    stream_output,
)
from stream_cruise.cli import main
from stream_cruise.prompt import antigravity_prompt
from stream_cruise.streamer import stream_text

__all__ = [
    "stream_text",
    "enable_streaming",
    "disable_streaming",
    "is_streaming_enabled",
    "stream_output",
    "antigravity_prompt",
    "main",
]
