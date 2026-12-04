"""
Automated unit tests for the stream_cruise package.
"""

from __future__ import annotations

import io
import logging
import sys
import unittest
from contextlib import redirect_stderr, redirect_stdout
from unittest.mock import patch

from rich.console import Console

from stream_cruise import (
    __version__,
    antigravity_prompt,
    disable_streaming,
    enable_streaming,
    is_streaming_enabled,
    stream_output,
    stream_text,
)
from stream_cruise.core import main


class TestStreamText(unittest.TestCase):
    """Tests for character-by-character text streaming."""

    def test_version_is_defined(self) -> None:
        self.assertEqual(__version__, "0.2.1")

    def test_streams_plain_and_markup_text(self) -> None:
        buffer = io.StringIO()
        console = Console(file=buffer, force_terminal=False, color_system=None)

        stream_text(
            "[bold cyan]Hello[/bold cyan] [italic]World[/italic]",
            delay=0,
            console=console,
        )

        self.assertEqual(buffer.getvalue(), "Hello World\n")

    def test_streams_with_delay_and_chunk_size(self) -> None:
        buffer = io.StringIO()
        console = Console(file=buffer, force_terminal=False, color_system=None)

        stream_text(
            "[bold green]Streamed[/bold green]!",
            delay=0.001,
            chunk_size=3,
            console=console,
        )

        self.assertEqual(buffer.getvalue(), "Streamed!\n")

    def test_preserves_ansi_codes_per_span(self) -> None:
        buffer = io.StringIO()
        console = Console(file=buffer, force_terminal=True, color_system="truecolor")

        stream_text("[bold cyan]Hi[/bold cyan]", delay=0.001, console=console)

        rendered = buffer.getvalue()
        self.assertIn("Hi", rendered)
        self.assertIn("\x1b[", rendered)

    def test_no_markup_prints_literal_brackets(self) -> None:
        buffer = io.StringIO()
        console = Console(file=buffer, force_terminal=False, color_system=None)

        stream_text("[bold]Literal[/bold]", delay=0, markup=False, console=console)

        self.assertEqual(buffer.getvalue(), "[bold]Literal[/bold]\n")

    def test_invalid_markup_falls_back_gracefully(self) -> None:
        buffer = io.StringIO()
        console = Console(file=buffer, force_terminal=False, color_system=None)

        stream_text("Path [/invalid/tag] works", delay=0, console=console)

        self.assertEqual(buffer.getvalue(), "Path [/invalid/tag] works\n")

    def test_negative_delay_raises_value_error(self) -> None:
        with self.assertRaises(ValueError):
            stream_text("Hello", delay=-0.1)

    def test_invalid_chunk_size_raises_value_error(self) -> None:
        with self.assertRaises(ValueError):
            stream_text("Hello", chunk_size=0)


class TestGlobalStreamingAndLogs(unittest.TestCase):
    """Tests for zero-integration stdout, stderr, and system logging capture."""

    def tearDown(self) -> None:
        disable_streaming()

    def test_stream_output_captures_print_and_system_logs(self) -> None:
        buffer = io.StringIO()
        logger = logging.getLogger("demo.worker")

        self.assertFalse(is_streaming_enabled())
        with redirect_stdout(buffer):
            with stream_output(delay=0, log_level=logging.INFO):
                self.assertTrue(is_streaming_enabled())
                print("Regular print works [0]")
                logger.info("System startup complete")
                logger.warning("Low fuel warning")
        self.assertFalse(is_streaming_enabled())

        output = buffer.getvalue()
        self.assertIn("Regular print works [0]", output)
        self.assertIn("[INFO] demo.worker: System startup complete", output)
        self.assertIn("[WARNING] demo.worker: Low fuel warning", output)

    def test_capture_stderr_and_restore(self) -> None:
        out_buf = io.StringIO()
        err_buf = io.StringIO()
        orig_out = sys.stdout
        orig_err = sys.stderr

        with redirect_stdout(out_buf), redirect_stderr(err_buf):
            enable_streaming(delay=0, capture_stderr=True)
            sys.stderr.write("Err line\n")
            disable_streaming()

        self.assertIs(sys.stdout, orig_out)
        self.assertIs(sys.stderr, orig_err)
        self.assertIn("Err line", err_buf.getvalue())


class TestAntigravityPrompt(unittest.TestCase):
    """Tests for the interactive blast-off prompt."""

    def test_prompt_streams_blast_off_for_entered_name(self) -> None:
        buffer = io.StringIO()
        console = Console(file=buffer, force_terminal=False, color_system=None)

        with patch("stream_cruise.prompt.Prompt.ask", return_value="Ada"):
            returned_name = antigravity_prompt(delay=0, console=console)

        output = buffer.getvalue()
        self.assertEqual(returned_name, "Ada")
        self.assertIn("Copy that, Ada!", output)
        self.assertIn("BLAST OFF!", output)

    def test_blank_name_defaults_to_explorer(self) -> None:
        buffer = io.StringIO()
        console = Console(file=buffer, force_terminal=False, color_system=None)

        with patch("stream_cruise.prompt.Prompt.ask", return_value="   "):
            returned_name = antigravity_prompt(delay=0, console=console)

        self.assertEqual(returned_name, "Explorer")
        self.assertIn("Explorer", buffer.getvalue())


class TestCLI(unittest.TestCase):
    """Tests for the CLI entry point."""

    def test_cli_with_text_argument(self) -> None:
        with patch("stream_cruise.cli.stream_text") as mock_stream:
            exit_code = main(
                ["Hello CLI", "--delay", "0", "--style", "bold green", "--chunk-size", "2"]
            )

        self.assertEqual(exit_code, 0)
        mock_stream.assert_called_once_with(
            "Hello CLI",
            delay=0.0,
            style="bold green",
            markup=True,
            chunk_size=2,
        )

    def test_cli_without_text_runs_prompt(self) -> None:
        with patch("stream_cruise.cli.antigravity_prompt") as mock_prompt:
            exit_code = main(["--delay", "0"])

        self.assertEqual(exit_code, 0)
        mock_prompt.assert_called_once_with(delay=0.0)


if __name__ == "__main__":
    unittest.main()
