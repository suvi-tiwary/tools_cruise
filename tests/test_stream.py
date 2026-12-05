import logging

from stream_cruise import disable_streaming, enable_streaming, stream_text


def test_app():
    enable_streaming(delay=0.02)

    print("Hello! Normal print() is working!")
    logging.info("System log INFO is working!")
    logging.warning("System log WARNING is working!")

    # disable_streaming()
    stream_text("Stream Cruise is working!", delay=0.02, style="bold cyan")


if __name__ == "__main__":
    test_app()
