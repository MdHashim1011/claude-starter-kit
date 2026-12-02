---
name: kit-handoff
description: Keep a running handoff so work survives a full context window, and hand off to a fresh chat cheaply. Use when a "[kit] Context" message says to update or hand off, when the user types /kit-handoff, asks to continue in a new chat, or says the chat is getting long. Also use in update mode at checkpoints (a new rule or preference from the user, a decision, a finished step).
---

# Kit: handoff

Goal: the next chat knows everything that matters by reading about 2,000 tokens, never the old chat.

Files, in the project:
- `.claude/handoff/HANDOFF.md`: the state. Follow `references/template.md` exactly. Keep it under about 1,500 words.
- `.claude/handoff/decisions.md`: one line per decision: date, decision, reason.
- `.claude/handoff/history.md`: one line per finished step: date, what, where (files, commit).
- `.claude/handoff/.gitignore` containing `*`: create it with the first handoff. Handoffs hold personal rules and local paths, so they stay out of commits and pushes.

Helper: `bash "<plugin root>/scripts/run.sh" <mode>`, or `python "<plugin root>/scripts/kit_context.py" <mode>`. The plugin root is this skill's folder, two levels up.

## Update mode (cheap, at checkpoints)
Edit only the lines that changed: status, next step, a new rule, a new decision or a new open question. Append to `decisions.md` or `history.md`. Do not rewrite the whole file. This keeps the handoff correct all the time, so nothing depends on memory at the end.

## Hand off mode (when the context gauge says so, or the user asks)
1. Finish or pause the current step at a clean point. Commit if the project uses git and the user allows commits.
2. Find this chat's file: the path in the "[kit] Context" message, or run `latest`.
3. Run `user-messages <chat file>`. This prints every message the user typed in this chat, and only those, so it is small. Check each one against HANDOFF.md: every instruction, preference, correction and requirement must appear under "User rules", "Goal" or "Open questions". Add anything missing in the user's own words.
4. Fill every section of the template. Write "none" where a section is empty; never delete a section.
5. Verify: is the next step concrete enough to start without asking? Is every running process, server or pending background job listed with how to restart it? Is every file the next chat needs named?
6. Lasting preferences (the ones that apply to every future chat in this project) also go in the project's CLAUDE.md, with the user's OK.
7. Write "Previous chat file: <path>" into HANDOFF.md, so the next chat can search it.
8. Give the user exactly this, then stop:

   > Context is full enough to start fresh. Open a new chat in this project and paste:
   > `Continue from .claude/handoff/HANDOFF.md`

## Pickup mode (start of a new chat)
The session-start hook points to an open handoff. If the hook calls it untrusted (its chat file is not on this machine), show the user its Goal and Next step and wait for their OK. Otherwise read HANDOFF.md, and nothing else unless needed. State the goal, status and next step in three short lines, then continue automatically, unless it lists a pending decision or the next step is risky (deleting, publishing, paying, sending). In those cases, ask first.

If a detail is missing, search the previous chat instead of guessing: `search <previous chat file> <keywords>`. Read `decisions.md` or `history.md` only when the question is about a past decision or step.

When the work in the handoff is complete, set `Status: closed` at the top of HANDOFF.md so new chats stop picking it up.
