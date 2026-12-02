# The floor (read just before writing UI code)

Hard rules. A user's explicit brief can override the taste rules (marked *taste*), but never the rest.

## Tokens and structure
- Every colour and font goes through a token (`:root` custom properties or the project's theme). No literal colours or `font-family` in component rules.
- One primary button style, one container width (capped and centred; gutters grow on wide screens), one radius per nesting level.
- No card inside a card. *taste:* no page built only from identical icon + heading + text cards.
- `overflow-x: clip` on html and body (not `hidden`, never `100vw` widths). Grid tracks holding media use `minmax(0, 1fr)`; long headings get `overflow-wrap: break-word; min-width: 0`.

## Accessibility (never waived)
- Text contrast ≥ 4.5:1 (large text ≥ 3:1); meaningful icons and control borders ≥ 3:1. Tint secondary text from the surface hue; never put grey text on a coloured surface.
- Every interactive element has a visible `:focus-visible` style. Never remove focus rings.
- Semantic HTML: landmarks, one `h1`, logical heading order, real `<button>`/`<a>`, labels on every input (a placeholder is not a label), `lang` on `<html>`, alt text that says what the image shows (empty alt for decorative images).
- Touch targets ≥ 44×44 px (iOS 44pt, Android 48dp), with ≥ 8 px between them.
- Body text ≥ 16 px, line-height about 1.5, measure 65–75 characters.
- Content is visible without JavaScript; every animation has a `prefers-reduced-motion: reduce` fallback.

## Motion
- Animate `transform` and `opacity` (plus filter, clip-path or shadow when smooth). Never `transition: all`; never animate width, height, top or left.
- One authored moment (a page-load sequence or one reveal), not the same fade-up on every section. Motion that answers a user action is welcome when it shows what changed. Use ease-out, and make exits faster than entrances.

## States
Every control has hover, focus, active, disabled, loading and error states; lists and data views have an empty state. Forms show errors next to the field, keep the user's input, and say how to fix it.

## Bans (generated-UI tells)
- *taste:* No eyebrow/kicker label above headings, and no tracked all-caps or small-caps labels. Labels use the body face, a step smaller, in sentence case.
- No gradient text; no purple-to-blue gradient; no emoji or Unicode glyphs as icons (use one consistent SVG icon set); no hand-drawn browser or OS window mockups.
- No single italic or coloured word inside a heading.
- No middle-dot meta strings, arrows glued to link text, or decorative status dots.
- *taste:* No coloured thick left borders on cards or callouts, no zero-blur offset "brutalist" shadows unless the direction is actually brutalist, no glass/blur as decoration.
- No invented metrics, testimonials, logo walls or case-study counts.
- No mono typeface as a "technical" costume (only for code, data or measurements).

## Browser surfaces
Theme what models usually forget: `::selection`, `caret-color`, focus rings, link underline offset, scrollbars where appropriate, and `font-variant-numeric: tabular-nums` in tables and figures.

## Performance
Size images explicitly to avoid layout shift; lazy-load below-the-fold media; prefer modern formats (AVIF/WebP); no blocking web fonts without `font-display: swap`; self-host fonts when possible.
