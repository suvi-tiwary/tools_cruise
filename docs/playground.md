# Live Playground

Test `stream_text()`, zero-integration system logs, and `antigravity_prompt()` right in your browser—and copy the generated Python call below.

<div class="sc-playground-card">
  <div class="sc-btn-row">
    <button type="button" class="sc-btn sc-btn-secondary" data-speed-delay="55" data-speed-chunk="1">Typewriter (55ms)</button>
    <button type="button" class="sc-btn sc-btn-secondary" data-speed-delay="25" data-speed-chunk="1">Normal (25ms)</button>
    <button type="button" class="sc-btn sc-btn-secondary" data-speed-delay="12" data-speed-chunk="3">Turbo Bulk (12ms / 3 chars)</button>
    <button type="button" class="sc-btn sc-btn-secondary" data-speed-delay="0" data-speed-chunk="1">Instant (0ms)</button>
  </div>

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
      <label for="sc-name-input">Astronaut Name</label>
      <input id="sc-name-input" class="sc-input" type="text" value="Suvi" />
    </div>
  </div>

  <div class="sc-control">
    <label for="sc-markup-input">Rich Markup Input</label>
    <textarea id="sc-markup-input" class="sc-textarea">[bold cyan]Stream Cruise v0.2.0[/bold cyan] — [italic magenta]Rich colors[/italic magenta], [underline yellow]font styles[/underline yellow], and [bold green]smooth terminal streaming[/bold green]!</textarea>
  </div>

  <div class="sc-btn-row">
    <button id="sc-run-stream" type="button" class="sc-btn sc-btn-primary">Run stream_text()</button>
    <button id="sc-run-logs" type="button" class="sc-btn sc-btn-secondary">Simulate enable_streaming() Logs</button>
    <button id="sc-run-prompt" type="button" class="sc-btn sc-btn-amber">Run antigravity_prompt()</button>
  </div>

  <div id="sc-terminal" class="sc-terminal">Click any button above to watch live character-by-character streaming...</div>

  <div class="sc-control">
    <label>Generated Python Call</label>
    <div id="sc-generated-code" class="sc-generated-code"></div>
  </div>
</div>

!!! tip "Run locally in Python"
    Install the package with `pip install stream-cruise` and run `stream-text` in your terminal.
