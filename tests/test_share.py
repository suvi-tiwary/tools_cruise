"""Test recording 5 terminal runs and exporting a clean Markdown doc for GPT/teammates."""

import logging
import tempfile
from pathlib import Path

from stream_cruise import export_terminal, stream_output


def test_share_last_5():
    with tempfile.TemporaryDirectory() as tmp:
        history_path = Path(tmp) / "history.jsonl"
        report_path = Path(tmp) / "terminal_share.md"

        # Simulate 5 separate terminal runs/tasks
        for step in range(1, 6):
            with stream_output(
                delay=0,
                label=f"python task_{step}.py",
                history_file=history_path,
            ):
                print(f"Running step {step}...")
                if step == 3:
                    for _ in range(10):
                        logging.error("Temporary timeout")
                else:
                    logging.info(f"Step {step} finished")

        markdown = export_terminal(
            last=5,
            output_file=report_path,
            history_file=history_path,
        )

        assert report_path.exists()
        assert "Terminal Session Report (Last 5 Runs)" in markdown
        assert "**User / Command:**" in markdown
        assert "**Output:**" in markdown
        assert "python task_1.py" in markdown
        assert "python task_5.py" in markdown
        assert "x10 (repeated: [ERROR] root: Temporary timeout)" in markdown
        assert "\x1b[" not in markdown

        print("Shareable Markdown preview:\n")
        print(markdown[:600] + "\n...")


if __name__ == "__main__":
    test_share_last_5()
