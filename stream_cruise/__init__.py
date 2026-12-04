"""
stream_cruise
=============

Stream Rich-styled text, print() output, and system logs character-by-character.
"""

from stream_cruise.capture import (
    disable_streaming,
    enable_streaming,
    is_streaming_enabled,
    stream_output,
)
from stream_cruise.prompt import antigravity_prompt
from stream_cruise.streamer import stream_text

__all__ = [
    "stream_text",
    "antigravity_prompt",
    "enable_streaming",
    "disable_streaming",
    "is_streaming_enabled",
    "stream_output",
    "__version__",
]
__version__ = "0.2.1"
