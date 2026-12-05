"""Save the latest 5 terminal runs into TERMINAL_REPORT.md (no extra code needed)."""

from stream_cruise import export_terminal

export_terminal(last=5, output_file="TERMINAL_REPORT.md")
print("Saved latest 5 runs to TERMINAL_REPORT.md")
