# Live Playground

Try `stream_text()`, zero-integration system logs, and `antigravity_prompt()` right in your browser before installing!

<div class="sc-playground-card">
  <div class="sc-controls">
    <div class="sc-control">
      <label for="sc-delay-input">Delay per tick (ms)</label>
      <input id="sc-delay-input" class="sc-input" type="number" min="0" max="200" value="25" />
    </div>
    <div class="sc-control">
      <label for="sc-chunk-input">Chunk size (chars)</label>
      <input id="sc-chunk-input" class="sc-input" type="number" min="1" max="10" value="1" />
    </div>
    <div class="sc-control">
      <label for="sc-name-input">Astronaut Name (Prompt)</label>
      <input id="sc-name-input" class="sc-input" type="text" value="Suvi" />
    </div>
  </div>

  <div class="sc-control">
    <label for="sc-markup-input">Rich Markup Input</label>
    <textarea id="sc-markup-input" class="sc-textarea">[bold cyan]Stream Cruise v0.2.0[/bold cyan] — [italic magenta]Rich colors[/italic magenta], [underline yellow]font styles[/underline yellow], and [bold green]smooth terminal streaming[/bold green]!</textarea>
  </div>

  <div class="sc-btn-row">
    <button id="sc-run-stream" class="sc-btn sc-btn-primary">Run stream_text()</button>
    <button id="sc-run-logs" class="sc-btn sc-btn-secondary">Simulate enable_streaming() Logs</button>
    <button id="sc-run-prompt" class="sc-btn sc-btn-pink">Run antigravity_prompt()</button>
  </div>

  <div id="sc-terminal" class="sc-terminal">Click any button above to watch live character-by-character streaming...</div>
</div>

!!! tip "Install locally for full Rich terminal support"
    Run `pip install stream-cruise` and `stream-text` in your terminal to test the native Python CLI.
