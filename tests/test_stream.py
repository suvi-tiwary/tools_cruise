import logging

from stream_cruise import disable_streaming, enable_streaming, stream_text


def test_app():
    enable_streaming(delay=0.02)

    print("Hello! Normal print() is working!")
    logging.info("System log INFO is working!")
    logging.warning("System log WARNING is working!")

    disable_streaming()
    stream_text("[bold cyan]Stream Cruise is working![/bold cyan]", delay=0.02)


if __name__ == "__main__":
    test_app()
