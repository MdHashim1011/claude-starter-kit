# Changelog

## 0.6.3 (3 December 2026)

The plugin code is the same as in 0.6.2. This release adds the attribution guard and collects the repository changes made since then.

- README: a new banner and stage diagram in light and dark versions. The banner shows a cabinet with one drawer per stage, and only the Design drawer is open, because only one lead skill loads per stage. Each stage now has its own icon.
- README: a screenshot of a real run that ends with the `Skills:` line, and a Questions section.
- Issue forms for bugs and suggestions, a pull request template, and a social preview card. Security reports go through GitHub's private report form.
- Catalog: GStack added as an opt-in extra. Graphify 0.9.125, GitHub MCP 2.3.0 and Hallmark 04977e1 reviewed.
- CI actions updated to their Node 24 releases.
- Attribution guard. START-HERE now asks whether Claude should stop adding its Co-Authored-By line and "Generated with Claude Code" to your commits and pull requests, and sets `attribution` in settings.json on yes. The rules block (now v0.6.3) asks for commits, PRs and releases that carry only your name. A new CI step, `tools/check_attribution.py`, fails when any commit message in this repository credits an AI tool.
- Unit tests: 26, up from 23.

## 0.6.2 (2 December 2026)

- START-HERE now works when `CLAUDE_CONFIG_DIR` points to another config folder. The prompt used to name `~/.claude` in four places, so a setup run with a custom folder could write to the wrong one. It now says "my config folder", which means `$CLAUDE_CONFIG_DIR` if set and `~/.claude` if not.
- The hooks follow the same rule. With `CLAUDE_CONFIG_DIR` set, a handoff written on this machine was marked untrusted, because the script only looked for chat files under `~/.claude`.
- Step 1 of START-HERE asks for one compact table, one row per item. The first clean-machine run printed a list that was hard to scan.
- Unit tests: 23, up from 22.
- The rules block in KIT-RULES.md has not changed and keeps its v0.6.1 marker.

## 0.6.1 (2 December 2026)

- The context gauge now counts how much a chat has grown since its first reply, not its total size. The first reply already carries the fixed setup (system prompt, skills, plugins and MCP instructions), which was 88K tokens on one test laptop, so the old count warned from the second message. After a compaction, the count starts again from the next reply.
- `KIT_WARN_TOKENS` and `KIT_HANDOFF_TOKENS` now mean growth since the first reply. The defaults stay at 100K and 130K. When the window is known (`KIT_CONTEXT_WINDOW`, a `[1m]` model, or a chat already past 200K tokens), the handoff also stays below 75% of it.
- The gauge line shows both numbers, for example `chat grew 38K tokens since its first reply; 127K in total`.
- Fixed: after an error or an interrupt, Claude Code writes a reply that reports zero tokens, and the gauge read the chat as empty. Those replies are now skipped.
- Unit tests: 22, up from 16.

## 0.6.0 (2 December 2026, first public release)

- Context gauge and handoff: hooks show the context level on every message, keep `.claude/handoff/HANDOFF.md` current, hand off before compaction, and let a new chat pick up the handoff automatically. Optional strict mode blocks automatic compaction.
- `kit-handoff` skill: update, hand off and pickup modes; cross-checks every user message so no instruction is lost; searches the old chat for details instead of rereading it.
- Safety: a handoff whose chat file is not on this machine (for example one inside a cloned repository) is treated as untrusted and waits for the user's OK. Handoff folders get their own `.gitignore`, so personal rules and paths are never pushed.
- The hygiene scanner keeps emoji intact (joiners and variation selectors after an emoji are no longer removed).
- START-HERE backs up `CLAUDE.md` and `settings.json` before changing them. INSTALL lists the marketplace-remove commands.
- START-HERE flags any version newer than the one the kit reviewed (or reviewed as "latest"), shows what changed, and asks before installing it.
- README states plainly that the credit savings are not measured numbers, and that the kit's rules are instructions Claude usually follows.
- Shorter context line below the warning level; START-HERE explains the 130K handoff default and how to change it.
- INSTALL adds Homebrew commands for macOS and Linux.
- Unit tests (`tests/test_kit.py`, 16 tests) for the hooks and the hygiene scanner, run in CI.
- New SECURITY.md, and a `Checks` workflow on every push (JSON and versions, Python compiles, hidden characters, catalog up to date). Workflow actions are pinned to exact commits.

## 0.5.0 (private)

- Free-only: Improve System (paid after a free tier) and Harness 2 (needs paid model access) moved to "not recommended".
- Lean (default) and Full (opt-in) profiles; every item shows its per-session weight.
- Fixed two install commands found by checking every command against its source: claude-mem@thedotmack, and the claude-plugins-official marketplace for Matt Pocock skills.
- KIT-RULES and the preflight router give a fallback for every lead that may not be installed.

## 0.4.0 (private)

- MdH Advanced Humanizer updated to 2.22.0.
- New groups: token savers and routing (RTK, Caveman, Graphify, omnitrix, ccusage), real-time info (last30days, Agent Reach), self-improvement (session history, Improve System, Harness 2).
- New core item: I have ADHD (answer-first replies).
- KIT-RULES: stages for big codebases, bulk work and current events; chat style vs published text rules so Caveman, answer-first and the humanizer never clash.
- START-HERE: separate yes-steps for token savers, real-time info and self-improvement.

## 0.3.0 (private)

- START-HERE.md replaces SETUP-PROMPT.md: one prompt that checks, installs or updates to the latest official versions, asks once per group, adds the kit rules, and reports.
- KIT-RULES.md: one lead skill per stage, cheapest-good path, a `Skills: used · skipped` line after each task.
- New core: Matt Pocock skills, Agent Skills (Addy Osmani), Karpathy guidelines, Ponytail, ECC (minimal hook mode), find-skills, watermarks-remover's clean-user-facing-text.
- New pack: Taste skill. New sections: credit savers (ccusage) and opt-in extras (claude-mem, Caveman, Headroom, Obscura, remove-ai-marks).
- MdH Advanced Humanizer 2.5.0 ships in this repo as its own plugin; kit-writing uses it for all user-facing text.

## 0.2.0 (private)

- Combined skills: `kit-design`, `kit-build`, `kit-security`, `kit-writing`, each loading detail files only at the stage that needs them.
- `project-preflight` routes each project to only the skills it needs, then stops for a go-ahead.
- `/skill-ecosystem` runs only when called.
- Catalog of 34 researched items with use-when / skip-when, licenses, costs and pins; generated from `tools/build_catalog.py`.
- Safe setup prompt (asks before every command), manual install guide, credits.
- Weekly upstream checker and GitHub workflow; nothing updates without review.
