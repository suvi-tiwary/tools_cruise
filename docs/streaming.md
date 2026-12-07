# Different Streaming

## 1. LLM & Event Streams (OpenAI, Gemini, Ollama, LangChain)

Pass any LLM stream or generator directly to `stream_text()`. It extracts tokens automatically from OpenAI chunks, Gemini `.text`, Ollama nested dicts, LangChain `.content`, and SSE `data:` lines—while prefetching in parallel and adapting speed so slow or bursty LLMs never lag behind:

=== "OpenAI / Gemini / Ollama"

    ```python
    from stream_cruise import stream_text

    # Works directly with OpenAI, Gemini, Ollama, or any generator!
    stream_text(llm_stream, delay=0.02, style="cyan")
    ```

=== "Custom Event Dicts"

    ```python
    from stream_cruise import stream_text

    def events():
        yield {"message": "[bold yellow]Step 1:[/bold yellow] Connecting...\n"}
        yield {"message": "[bold green]Step 2:[/bold green] Connected!"}

    stream_text(events(), delay=0.02)
    ```

<div class="sc-output-wrap" data-delay="24" data-stream="[bold cyan]Hello from OpenAI / Gemini / Ollama![/bold cyan]\n[bold yellow]Step 1:[/bold yellow] Connecting...\n[bold green]Step 2:[/bold green] Connected!">
  <div class="sc-output-bar">
    <div class="sc-output-dots">
      <span class="sc-dot sc-dot-red"></span>
      <span class="sc-dot sc-dot-amber"></span>
      <span class="sc-dot sc-dot-green"></span>
      <span>Event Stream Output</span>
    </div>
    <button type="button" class="sc-replay-btn">Replay</button>
  </div>
  <div class="sc-output-screen"></div>
</div>

---

## 2. Async Streams

Use `background=True` inside `enable_streaming()` so `print()` and `logging` inside `async def` functions stream without blocking `await asyncio.sleep(...)`, or `await stream_text()` on an async generator:

=== "Async print() & logs"

    ```python
    import asyncio
    from stream_cruise import enable_streaming

    enable_streaming(delay=0.03, background=True)

    async def fetch_data():
        print("Connecting to server...")
        await asyncio.sleep(1)
        print("Done!")

    asyncio.run(fetch_data())
    ```

=== "Async generator"

    ```python
    import asyncio
    from stream_cruise import stream_text

    async def token_stream():
        for word in ["Async ", "stream ", "works!"]:
            await asyncio.sleep(0.05)
            yield word

    asyncio.run(stream_text(token_stream(), delay=0.02))
    ```

<div class="sc-output-wrap" data-delay="26" data-stream="Connecting to server...\nDone!\n[bold cyan]Async stream works![/bold cyan]">
  <div class="sc-output-bar">
    <div class="sc-output-dots">
      <span class="sc-dot sc-dot-red"></span>
      <span class="sc-dot sc-dot-amber"></span>
      <span class="sc-dot sc-dot-green"></span>
      <span>Async Stream Output</span>
    </div>
    <button type="button" class="sc-replay-btn">Replay</button>
  </div>
  <div class="sc-output-screen"></div>
</div>

---

## 3. Time & Space (`measure`)

Track how much **time** (`us`, `ms`, `s`) and **memory space** (`B`, `KB`, `MB`) a DSA problem, install step, or any code block uses—and stream the result cleanly:

=== "Decorator (`@measure`)"

    ```python
    from stream_cruise import measure

    @measure("DSA: Two Sum")
    def two_sum(nums, target):
        seen = {}
        for i, num in enumerate(nums):
            if target - num in seen:
                return seen[target - num], i
            seen[num] = i

    two_sum(list(range(10_000)), 19_997)
    ```

=== "Context Block (`with measure()`)"

    ```python
    from stream_cruise import measure

    with measure("Sort 20k items") as stats:
        data = sorted(range(20_000, 0, -1))

    print(f"Elapsed: {stats.elapsed_ms:.2f} ms, Peak: {stats.peak_bytes} bytes")
    ```

<div class="sc-output-wrap" data-delay="24" data-stream="[bold cyan]DSA: Two Sum[/bold cyan]  [bold green]✓ DONE[/bold green]\n  [dim]Time :[/dim] [bold yellow]2.15 ms[/bold yellow]\n  [dim]Space:[/dim] [bold magenta]412.50 KB peak[/bold magenta] [dim](net +128 B)[/dim]">
  <div class="sc-output-bar">
    <div class="sc-output-dots">
      <span class="sc-dot sc-dot-red"></span>
      <span class="sc-dot sc-dot-amber"></span>
      <span class="sc-dot sc-dot-green"></span>
      <span>Time &amp; Space Output</span>
    </div>
    <button type="button" class="sc-replay-btn">Replay</button>
  </div>
  <div class="sc-output-screen"></div>
</div>

---

## 4. Shareable Terminal Docs (`export_terminal` / `--share`)

Every run using `enable_streaming()` or `stream-text --capture` is saved cleanly (with colors/ANSI codes stripped and **User / Command** separated from **Output**). Export your last 5 runs into a clean Markdown README ready for **ChatGPT** or **teammates**:

=== "CLI (`--share`)"

    ```bash
    # Capture any command cleanly
    stream-text --capture "python app.py"

    # Export your previous 5 runs to TERMINAL_REPORT.md
    stream-text --share 5
    ```

=== "Python (`export_terminal`)"

    ```python
    from stream_cruise import export_terminal

    export_terminal(last=5, output_file="TERMINAL_REPORT.md")
    ```

<div class="sc-output-wrap" data-delay="20" data-stream="[bold cyan]# Terminal Session Report (Last 5 Runs)[/bold cyan]\n[dim]User / Command and Output separated cleanly with zero ANSI clutter[/dim]\n[bold green]✓ Saved last 5 terminal runs to TERMINAL_REPORT.md[/bold green]">
  <div class="sc-output-bar">
    <div class="sc-output-dots">
      <span class="sc-dot sc-dot-red"></span>
      <span class="sc-dot sc-dot-amber"></span>
      <span class="sc-dot sc-dot-green"></span>
      <span>Markdown Export Output</span>
    </div>
    <button type="button" class="sc-replay-btn">Replay</button>
  </div>
  <div class="sc-output-screen"></div>
</div>
