---
name: project-preflight
description: Mandatory preflight for new work. Use BEFORE any code or design whenever the user asks to start, create, build, bootstrap or scaffold a new project, app, site, tool or prototype, or types /project-preflight. Clarifies the goal, picks only the skills and tools this project needs, and produces a short Project Capability Plan. Not for questions or for edits inside an existing project.
---

# Project preflight

Cheap and local: no web research unless a needed capability is missing.

## Steps
1. **Read first.** The project folder, any CLAUDE.md/AGENTS.md/README, and the user's stated preferences and earlier corrections.
2. **Clarify once.** Restate the goal in one line. Ask one batched message with only the questions whose answers would change the plan (usually 1–3): who it's for, the must-have outcome, constraints (free-only, platform, deadline, privacy). If the request already answers them, ask nothing and state your assumptions.
3. **Classify.** Project type, stack, privacy class (public / internal / personal data / secrets), cost limits, and deliverables.
4. **Route.** Read `references/router.md` and pick only the rows this project needs. Check that each picked skill is installed (it appears in your skill list) and each CLI responds to `--version`. Anything missing goes into the plan as "missing", with its install command. Never install without the user's OK.
5. **Plan.** Show this, and nothing longer:

   | Stage | Skill / tool | Why this project needs it | Ready? | Cost / permissions |
   |---|---|---|---|---|

   Then the workflow order, acceptance criteria (how we will know it's done), and open risks.
6. **Stop.** End your turn after the plan with one go-ahead question (for example "Start with step 1?"). Create no project files in this turn, even if the request said "build". The only exception: the user explicitly said to skip planning. Then state your assumptions in two lines and proceed.
