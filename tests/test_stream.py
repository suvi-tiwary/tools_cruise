import logging

from stream_cruise import enable_streaming, stream_text


def test_app():
    # Turn on automatic streaming for normal print() and logging calls
    enable_streaming(delay=0.02)

    print("Hello! Normal print() is working!")
    logging.info("System log INFO is working!")
    logging.warning("System log WARNING is working!")

    # stream_text() always streams with Rich colors and styles
    stream_text("[bold cyan]Stream Cruise is working![/bold cyan]", delay=0.02)


if __name__ == "__main__":
    test_app()
