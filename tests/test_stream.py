"""Simple check to verify print(), system logs, and stream_text() work."""

import logging

from stream_cruise import disable_streaming, enable_streaming, stream_text


def main() -> None:
    enable_streaming(delay=0.02)

    print("Hello! Normal print() is streaming!")
    logging.info("System log INFO is working!")
    logging.warning("System log WARNING is working!")

    disable_streaming()
    stream_text("[bold cyan]Styled text streaming works too![/bold cyan]", delay=0.02)


if __name__ == "__main__":
    main()
