# Router: the right skill at the right stage

Use a row only when its trigger is true for this project. Everything else stays off, which saves tokens. One leader per stage. If a lead is not installed, use the next option in its cell; mark missing items in the plan and install nothing without the user's OK.

| Stage | Trigger | Lead | Skip when |
|---|---|---|---|
| Requirements | goal or scope unclear | Matt Pocock skills (to-spec, grilling, triage); `superpowers:brainstorming` for open-ended ideas | the request is already specific |
| Plan | more than a few files or more than a day of work | `superpowers:writing-plans`; `kit-build` step 3 for small features | trivial or single-file work |
| Build code | any code | `kit-build`, with Ponytail and Karpathy guidelines for style | — |
| Language review / build fix | the stack has an ECC reviewer or resolver | ECC agents and skills | no matching language |
| Reviews, performance, launch | risky change, release, or the user asks | Agent Skills (Addy Osmani), `/eg-precommit-review` | routine edits |
| UI / visual | anything users see | `kit-design`; adds UI/UX Pro Max, Hallmark, Taste skill if installed | CLI, API, data-only work |
| Library docs | unfamiliar or fast-moving APIs | Context7 | stable, well-known APIs |
| Debug | a failure or wrong output | `kit-build` → references/debug.md | — |
| Security | auth, input, files, payments, tokens, personal data, or before deploy/push | `kit-security`; gitleaks, OSV-Scanner | throwaway prototypes with no data |
| Writing / publish | README, docs, GitHub text, posts, anything published | `kit-writing` (MdH Advanced Humanizer, then clean-user-facing-text) | code-only changes |
| Missing capability | nothing installed covers it | find-skills (`npx skills find <topic>`); install only with the user's OK | — |

Packs (suggest only when the project type calls for them; install only on the user's OK): Supabase, Cloudflare, Apple HIG, Gemini, NVIDIA, mcp-builder, Anthropic document skills, Playwright MCP, Impeccable, UI/UX Pro Max, Hallmark, Taste skill.
