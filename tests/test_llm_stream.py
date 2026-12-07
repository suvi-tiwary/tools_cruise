"""Real Ollama (gemma3:4b) streaming test using stream-cruise."""

import json
import urllib.request

from stream_cruise import measure, stream_text


def ollama_chat_stream(prompt: str, model: str = "gemma3:4b"):
    """Yield real streaming chunks from a local Ollama server."""
    payload = json.dumps(
        {
            "model": model,
            "messages": [{"role": "user", "content": prompt}],
            "stream": True,
        }
    ).encode("utf-8")

    request = urllib.request.Request(
        "http://127.0.0.1:11434/api/chat",
        data=payload,
        headers={"Content-Type": "application/json"},
        method="POST",
    )

    with urllib.request.urlopen(request, timeout=120) as response:
        for raw_line in response:
            line = raw_line.decode("utf-8").strip()
            if line:
                yield json.loads(line)


def test_real_ollama():
    prompt = "In two short sentences, explain what Python generators do."
    stream_text(f"[bold yellow]Prompt:[/bold yellow] {prompt}", delay=0.01)

    with measure("Ollama gemma3:4b stream"):
        stream_text(
            ollama_chat_stream(prompt, model="gemma3:4b"),
            delay=0.02,
            style="cyan",
        )


if __name__ == "__main__":
    test_real_ollama()
