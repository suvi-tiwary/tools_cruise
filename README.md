# 🚀 Stream Cruise

### Make your Python terminal output come alive.

Stream Cruise makes your Python terminal output appear smoothly, as your program runs. It works with your existing `print()` statements and Python logs, so you don't need to rewrite your code.

<p align="center">
  <a href="https://pypi.org/project/stream-cruise/">
    <img src="https://img.shields.io/pypi/v/stream-cruise?color=B65E3C&style=flat-square" alt="PyPI version">
  </a>
  <a href="https://pypi.org/project/stream-cruise/">
    <img src="https://img.shields.io/pypi/dm/stream-cruise?color=78845A&style=flat-square" alt="Downloads">
  </a>
  <a href="LICENSE">
    <img src="https://img.shields.io/github/license/suvi-tiwary/tools_cruise?color=E9B16C&style=flat-square" alt="License">
  </a>
  <a href="https://github.com/suvi-tiwary/tools_cruise">
    <img src="https://img.shields.io/github/stars/suvi-tiwary/tools_cruise?style=flat-square&color=B65E3C" alt="GitHub stars">
  </a>
</p>

<p align="center">
  <a href="https://suvi-tiwary.github.io/tools_cruise/">Documentation</a> ·
  <a href="#-quick-start">Quick Start</a> ·
  <a href="#-features">Features</a> ·
  <a href="#-cli-commands">CLI</a> ·
  <a href="#-contributing">Contributing</a>
</p>

---

## 👀 See It in Action

Instead of printing everything at once, Stream Cruise displays your output gradually.

```python
import logging
from stream_cruise import enable_streaming

enable_streaming(delay=0.02)

print("Starting application...")

logging.info("Database connected")
logging.warning("Cache usage is getting high")
logging.error("Connection failed")
```

### Terminal output

```text
Starting application...

INFO     Database connected
WARNING  Cache usage is getting high
ERROR    Connection failed
```

Your normal Python code stays the same. Stream Cruise handles the streaming.

---

## ✨ Why Stream Cruise?

| Feature | What it does |
|---|---|
| Automatic streaming | Streams existing `print()` statements automatically |
| Logging support | Displays Python logs with different colors for each level |
| Rich formatting | Supports bold, italic, underline and custom colors |
| Fast rendering | Uses an optimized engine to process styled text in spans |
| Safe brackets | Handles normal text like `items[0]` without treating it as broken formatting |
| Interactive CLI | Includes ready-to-use terminal commands and an interactive prompt |

---

## 📦 Installation

Install Stream Cruise directly from PyPI:

```bash
pip install stream-cruise
```

[View on PyPI →](https://pypi.org/project/stream-cruise/)

---

## ⚡ Quick Start

### 1. Import the package

```python
from stream_cruise import enable_streaming
```

### 2. Enable streaming

```python
enable_streaming(delay=0.02)
```

### 3. Write normal Python code

```python
import logging
from stream_cruise import enable_streaming

enable_streaming(delay=0.02)

print("Welcome to Stream Cruise!")

logging.info("Application started")
logging.warning("Memory usage is high")

for i in range(5):
    print(f"Processing task {i + 1}")
```

That's it! Your existing print statements and Python logs are now streamed automatically.

---

## 🧩 Different Ways to Use It

### 1. Automatic Streaming

Want all your application output to stream?

```python
from stream_cruise import enable_streaming

enable_streaming(delay=0.02)

print("Hello from Stream Cruise!")
```

You can turn streaming off whenever you need:

```python
from stream_cruise import disable_streaming

disable_streaming()
```

### 2. Stream Only a Specific Block

Don't want streaming everywhere? Use `stream_output()`.

```python
from stream_cruise import stream_output

with stream_output(delay=0.02, chunk_size=2):
    print("Only this block uses streaming")
```

### 3. Stream Styled Text

Use Rich formatting to make your terminal output more expressive.

```python
from stream_cruise import stream_text

stream_text(
    "[bold]Application Started[/bold]",
    delay=0.03
)

stream_text(
    "[italic]Loading your data...[/italic]",
    delay=0.03
)

stream_text(
    "[bold green]Deployment Complete![/bold green]",
    delay=0.03
)
```

### 4. Interactive Terminal Prompt

Try the built-in interactive prompt:

```python
from stream_cruise import antigravity_prompt

antigravity_prompt()
```

---

## ⚙️ How It Works

Stream Cruise makes terminal output easier to follow through a simple process.

<p align="center">
  <img src="docs/assets/images/overview.svg" alt="Stream Cruise architecture" width="90%">
</p>

**In simple terms:**

1. Your Python program prints text or creates a log.
2. Stream Cruise captures the output.
3. Its rendering engine processes the text and styles.
4. The result appears gradually in your terminal.

### Under the hood

The optimized span engine processes Rich-styled text in segments instead of rendering each character separately. This reduces repeated formatting work.

---

## 🖥️ CLI Commands

Stream Cruise also comes with command-line tools.

### Run the interactive prompt

```bash
stream-text
```

### Stream custom text

```bash
stream-text "[bold green]Deployment complete![/bold green]" --delay 0.02 --chunk-size 2
```

### Check the installed version

```bash
stream-text --version
```

---

## 📚 Documentation

Want to explore more?

Visit the complete documentation:

**[Stream Cruise Documentation →](https://suvi-tiwary.github.io/tools_cruise/)**

You'll find:
- Installation and quick start
- Automatic streaming
- Logging support
- Rich text formatting
- How the rendering engine works
- API and CLI reference

---

## 🤝 Contributing

Contributions are welcome!

If you find a bug, have an idea, or want to improve Stream Cruise:

1. Fork this repository.
2. Create a new branch.
3. Make your changes.
4. Run the tests.
5. Open a pull request.

```bash
git clone https://github.com/suvi-tiwary/tools_cruise.git

cd tools_cruise

git checkout -b feature/your-feature
```

---

## 📄 License

This project is licensed under the **MIT License**.

See the [LICENSE](LICENSE) file for details.

---

## 👩‍💻 Author

**Suvi Tiwary**

- GitHub: [@suvi-tiwary](https://github.com/suvi-tiwary)
- Project: [Stream Cruise](https://github.com/suvi-tiwary/tools_cruise)
- Documentation: [Tools Cruise](https://suvi-tiwary.github.io/tools_cruise/)
- Package: [stream-cruise on PyPI](https://pypi.org/project/stream-cruise/)

---

<p align="center">
  <b>Less waiting. Better terminal output. 🚀</b>
  <br>
  Made with ❤️ for Python developers.
</p>
