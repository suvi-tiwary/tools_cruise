# Getting Started

## 1. Install `stream-cruise`

Install from PyPI using `pip`:

```bash
pip install stream-cruise
```

*(Requires Python 3.9 or newer.)*

## 2. Your First Script

Create a Python file (for example `app.py`) and run:

```python
import logging
from stream_cruise import enable_streaming

# Turn on automatic streaming for print() and logs
enable_streaming(delay=0.02)

print("Hello! Your terminal text is now streaming.")
logging.info("Everything is working smoothly.")
```

Run it:

```bash
python app.py
```

## 3. Try the Built-In CLI

Once installed, you can also run `stream-cruise` directly from your terminal:

```bash
stream-text
```

This starts the interactive greeting prompt and streams a colorful blast-off message.
