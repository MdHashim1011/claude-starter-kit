# Verify (one batched look)

Budget: one look, one fix batch, at most one confirming look. Batch every check against the same render.

Render at 375 px and at 1280×800, plus 1920 px for marketing pages. Use whatever tool is available: the browser pane, Playwright MCP, Chrome DevTools MCP or a screenshot script. If none works, read the code against this list and say "not rendered".

Check:
- [ ] Brief coverage: every requirement is present and findable within seconds.
- [ ] First screen: headline, one sentence and the primary action are visible at 1280×800 without scrolling (Persuade mode).
- [ ] No horizontal scroll at 375 px; nothing overflows with real copy; headings balance.
- [ ] Contrast meets the floor in light mode and dark mode, if both exist.
- [ ] Keyboard: Tab reaches every control in visual order, focus is visible, and Escape closes overlays.
- [ ] States exist: hover, focus, disabled, loading, error, empty.
- [ ] Reduced motion: animation stops or simplifies; content is visible without JS.
- [ ] Spacing: tight inside groups, generous between groups, more space above a heading than below it.
- [ ] Mirror test: nothing on the page is from the default clusters unless the brief asked for it.
- [ ] Copy: real, specific, plain; no invented numbers or quotes; buttons name their action.

Report honestly: what was rendered and checked, what was only read in code, and what remains open.
