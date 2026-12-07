import ollama

from stream_cruise import enable_streaming

enable_streaming(delay=0.02, style="cyan")

stream = ollama.chat(
    model="gemma3:4b",
    messages=[
        {"role": "system", "content": "You are a helpful Python tutor."},
        {"role": "user", "content": "Explain Python generators in 2 short sentences."},
    ],
    stream=True,
)

print(stream)
