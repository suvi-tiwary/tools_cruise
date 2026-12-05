# Styled Text (`stream_text`)

Use `stream_text()` whenever you want Rich colors and font styles (bold, italic, underline), or run `antigravity_prompt()` for an interactive greeting.

=== "Rich Markup"

    ```python
    from stream_cruise import stream_text

    stream_text(
        "[bold cyan]Welcome![/bold cyan] [italic magenta]Streaming with colors[/italic magenta]",
        delay=0.03,
    )
    ```

=== "Base Style"

    ```python
    from stream_cruise import stream_text

    stream_text("Stream Cruise is working!", delay=0.02, style="bold cyan")
    ```

=== "Interactive Prompt"

    ```python
    from stream_cruise import antigravity_prompt

    name = antigravity_prompt()
    ```

<div class="sc-output-wrap" data-delay="28" data-stream="[bold cyan]Welcome![/bold cyan] [italic magenta]Streaming with colors[/italic magenta]\n[bold cyan]Stream Cruise is working![/bold cyan]">
  <div class="sc-output-bar">
    <div class="sc-output-dots">
      <span class="sc-dot sc-dot-red"></span>
      <span class="sc-dot sc-dot-amber"></span>
      <span class="sc-dot sc-dot-green"></span>
      <span>Styled Text Output</span>
    </div>
    <button type="button" class="sc-replay-btn">Replay</button>
  </div>
  <div class="sc-output-screen"></div>
</div>
