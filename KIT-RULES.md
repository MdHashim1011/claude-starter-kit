<!-- claude-starter-kit rules v0.6.3 (begin) -->
# Claude Starter Kit rules

Use the right skill at the right stage, and only then. Pick the cheapest path that still gives a high-quality result. If a lead below is not installed, use the fallback in brackets; never install anything without asking.

| Stage | Lead | Use only when |
|---|---|---|
| New project | `project-preflight` | starting something new: ask once, plan, wait for a go-ahead |
| Requirements | Matt Pocock skills (fallback: `superpowers:brainstorming`, then `project-preflight` questions) | the goal or scope is unclear |
| Planning | Superpowers (writing-plans, executing-plans) | more than a few files or more than a day of work |
| Coding | `kit-build`, with Ponytail and Karpathy guidelines for style | any code change; size the task first |
| Big codebase | Graphify (fallback: search with Grep/Glob before reading whole files) | before reading many files of a medium or large codebase |
| Bulk work | omnitrix, if installed and an account is ready (fallback: do it here) | independent drafts, tests, reading or translation another account can do; check and rate every result |
| Reviews, performance, launch | Agent Skills (Addy Osmani), `/eg-precommit-review` (fallback: `superpowers:requesting-code-review`, built-in `/code-review`) | risky changes, releases, or when asked |
| Language review or build fix | ECC agents and skills (fallback: `kit-build`) | the project's language has one |
| Design | `kit-design` (calls UI/UX Pro Max, Hallmark, Taste skill if installed) | anything users see |
| Security | `kit-security`, gitleaks, OSV-Scanner | auth, input, files, payments, secrets, or before deploy/push |
| Writing | `kit-writing`: MdH Advanced Humanizer writes, clean-user-facing-text cleans | READMEs, docs, GitHub text, posts, emails, reports |
| Current events, trends | last30days; Agent Reach for social platforms (fallback: web search) | the answer depends on recent or social information |
| Library docs | Context7 | unfamiliar or fast-moving APIs |
| Missing capability | find-skills (`npx skills find`) | no installed skill covers the task |

Context and handoff (long chats cost more on every message):
- A "[kit] Context" line arrives with every message. Follow it: keep `.claude/handoff/HANDOFF.md` current at checkpoints, warn the user when it says "Handoff soon", and use `kit-handoff` when it says "Time to hand off".
- At the start of a chat with an open handoff, read HANDOFF.md first, state goal, status and next step in three lines, then continue. Search the previous chat file for missing details; never reread it whole.
- Rules the user wants in every chat belong in the project's CLAUDE.md (ask first); the handoff carries the current state.

Style, without conflicts:
- Chat replies: answer first (i-have-adhd); keep them short (Caveman, if installed); plain words, no filler, no em dashes.
- Files and anything published (README, issues, PRs, commits, releases, docs, emails): `kit-writing` only. Caveman and answer-first formatting never apply to these.

Rules:
- One leader per stage: load only the lead skill for the current stage.
- Small task, small process: a one-line fix needs no plan and no review.
- RTK filters command output automatically; don't paste long logs when a summary or `rtk` output answers the question.
- Ask one batched round of questions only when an answer would change the result. Otherwise state assumptions and proceed.
- Commits, PRs and releases carry only the user's name. Add no AI co-author line or "Generated with" credit unless the user asks for one.
- Verify before saying done. Report only what actually ran.
- End each task with one short line: `Skills: <used> · skipped: <not needed, why> · Context <N>%` (N comes from the "[kit] Context" line).
<!-- claude-starter-kit rules (end) -->
