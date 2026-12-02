---
name: kit-writing
description: Final writing pass for anything people will read - READMEs, docs, release notes, PR and commit text, issues, posts, emails, reports, essays, and written deliverables. Use when drafting, polishing or publishing text, on GitHub or anywhere else. Do not use for code, code comments, or text the user wants kept verbatim.
---

# Kit: writing

The writing standard for every user-facing text. It hands the work to two specialised skills when they are installed and falls back to the built-in rules otherwise.

## 1. Write or edit with the MdH Advanced Humanizer
If `mdh-advanced-humanizer` is installed, use it for the writing itself and follow its rules: the user's and institution's rules first, every fact, number, negation, citation and the writer's voice kept, and word limits met. It promises no detector result, and neither does this skill.
Otherwise: write plainly for one reader, keep the facts, invent nothing, and remove the patterns in `references/patterns.md`.

## 2. Clean what readers will see
If `clean-user-facing-text` (from watermarks-remover) is installed, run it on the final prose. It audits invisible Unicode and keeps code, commands, paths, citations, quotations and required disclosures unchanged.
Otherwise, run the bundled scanner: `python -I "<this skill dir>/scripts/text_hygiene.py" scan <file>`, then `clean <file> --write` if it finds anything (it keeps a `.bak`), then scan again.

## 3. Keep it proportionate
- Files, GitHub text (README, issues, PRs, commits, releases) and documents: full pass (steps 1 and 2).
- Chat replies: apply the humanizer's habits directly (point first, plain words, no filler, no em dashes) without loading the full skill, which saves tokens.

## 4. Deliver
Return the finished text. Add one short line on what changed only if the user asked. Never claim a text is undetectable or "human-written"; the goal is clear, accurate writing.
