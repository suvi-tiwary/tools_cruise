"""Simple test showing repeated errors collapsing into a bold red x50 counter."""

import logging

from stream_cruise import disable_streaming, enable_streaming


def test_repeated_errors():
    enable_streaming(delay=0.01)

    for _ in range(10):
        logging.error("Connection timed out")
        print("hello")

    print("Recovered and continuing!")
    disable_streaming()


if __name__ == "__main__":
    test_repeated_errors()
