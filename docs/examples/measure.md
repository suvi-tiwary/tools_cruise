# Time & Space (`measure`)

Track how much **time** (`us`, `ms`, `s`) and **memory space** (`B`, `KB`, `MB`) a DSA problem, install step, or any code block uses—and stream the result cleanly.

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
