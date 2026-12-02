---
name: kit-design
description: Design and build user interfaces that look deliberately designed, not generated - landing pages, marketing sites, app screens, dashboards, components, forms, and iOS/Android screens. Use when creating, redesigning, polishing or reviewing anything visual. Do not use for backend, data or non-visual work, or for a one-line style fix the user fully specified.
---

# Kit: design

One workflow that combines the strongest ideas of Impeccable, UI/UX Pro Max, Hallmark, Anthropic's frontend-design and taste-skill (credits in NOTICE). Work through the stages in order. Load each reference file only at the stage that names it; that is where the credit savings come from.

## Stage 0: Read before asking
Look for DESIGN.md / PRODUCT.md / design tokens, the stack (package.json, Tailwind config, `:root` variables, pubspec, Xcode project), existing fonts, palette and components. A committed system wins over everything below, and refinement keeps it.

## Stage 1: Ask once, only what is missing
Send one message covering the gaps among:
1. **Material:** real screenshots, photos, numbers, quotes or logos you may use. Without them, use labelled stand-ins. Never invent a metric, testimonial or logo.
2. **Audience** and **the one action** the screen should drive.
3. **Tone:** an extreme (editorial, technical, soft, playful, luxury, austere...). "Clean and modern" is not a tone.
4. **Platform/stack**, if it can't be detected.

If the user says "go ahead", or the prompt already answers everything, do not ask. State the inferences in one line and continue.

## Stage 2: Pick the mode (sets the ambition)
- **Persuade** (landing, pricing, campaign): bold, one memorable signature.
- **Operate** (app UI, dashboards, settings, tools): precision, scanability, familiar patterns.
- **Read** (docs, articles): structure for comprehension, then a reading experience worth staying in.
- **Experience** (portfolio, gallery): the work leads, the interface recedes.
Pick the mode from the surface, not the company: a dev-tool's landing page is still Persuade.

## Stage 3: Direction plan (new surfaces only; skip for refinements)
Read `references/direction.md`, then write a compact plan of at most 8 lines: palette (4–6 named hex values), type (1–2 families with roles), layout concept, the signature element, and principles. Run the mirror test against the default clusters listed in direction.md. Revise any line that matches what you'd produce for any similar brief, and say what you changed.

## Stage 4: Build
Read `references/floor.md` immediately before writing UI code, then follow it without reciting it. Use the project's stack and conventions. If `ui-ux-pro-max` is installed, its search tool may supply palettes, font pairs or stack rules. If `hallmark` is installed and Node is available, its `sloplint` may check the output. Both are optional; the floor alone is enough.
- Native iOS/Android/desktop: read `references/platforms.md` first.

## Stage 5: Verify once, batched
Read `references/verify.md`. Render it if you can (browser tool, Playwright, screenshots) at mobile and desktop widths. Do one look, one fix batch, and at most one confirming look. If you cannot render, say so; never claim a visual check you did not do.

## Stage 6: Report (short)
What you assumed, which slots are stand-ins and what belongs there, what you could not verify, and the one piece of real material that would improve the result most.
