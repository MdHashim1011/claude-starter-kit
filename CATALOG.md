# Catalog

Reviewed 2026-12-02. Generated from `tools/build_catalog.py`; edit that file, not this one.

START-HERE.md installs the Lean set by default and offers Full as an opt-in. Every item here is free to use. Every line says when to use an item and when to leave it off, because unused skills still cost context.

## In this repo

| Area | Name | Profile | Weight per session | What it does | Use when | Skip when | License | Cost / privacy | Note |
|---|---|---|---|---|---|---|---|---|---|
| Start & plan | project-preflight | lean | light: kit skill, loads by stage | Asks once, picks only the skills a new project needs, writes a short plan, then waits for your go-ahead. | starting any new project, app, site or tool | questions; edits inside an existing project | MIT | free, local |  |
| Build & debug | kit-build | lean | light: kit skill, loads by stage | Coding workflow sized to the task: smallest complete change, test-first for real logic, root-cause debugging, verify before saying done. | any code change | pure questions; visual design; security reviews | MIT | free, local | Built from Superpowers, Ponytail, Karpathy guidelines, Matt Pocock skills. |
| Design & UI | kit-design | lean | light: kit skill, loads by stage | One design workflow: read the project, ask once, pick a mode, plan a direction that avoids the generic AI look, build on a strict quality floor, check once. | anything users see: pages, app screens, components, mobile UI | backend or data work; a fully specified one-line style fix | MIT | free, local | Built from Impeccable, UI/UX Pro Max, Hallmark, frontend-design, taste-skill, Apple HIG. |
| Security | kit-security | lean | light: kit skill, loads by stage | Security review: secrets and dependency scan, attack-class checklist, findings with real impact and calibrated severity. | auth, input, files, payments, tokens, personal data, or before any deploy or public push | ordinary edits that touch none of those | MIT | free; OSV sends package names to osv.dev | Built from Cloudflare security-audit and OWASP. |
| Writing & publishing | kit-writing | lean | light: kit skill, loads by stage | Final writing pass for everything people read: the MdH Advanced Humanizer writes, clean-user-facing-text cleans. | READMEs, docs, GitHub text, posts, emails, reports | code; text kept verbatim | MIT | free, local | Falls back to built-in rules if the two writing skills are missing. |
| Writing & publishing | MdH Advanced Humanizer | lean | light: 1 skill | Writes and rewrites any text so it reads like a careful person wrote it for one reader, keeping every fact, number, citation and the writer's voice. Citation formatting, voice profile, word-count and meaning-loss checks. | any writing or editing | code | MIT | free; DOI lookups go to doi.org only when you give a DOI | By the kit's author. Checks how machine-like a text is before editing, cleans hidden characters, keeps disclosures; promises no detector result. |
| Context & handoff | kit-handoff (context gauge) | lean | light: kit skill, loads by stage | Shows how full the chat is on every message, keeps a small HANDOFF.md up to date, and hands off to a fresh chat before compaction; the new chat picks it up automatically. | every session (hooks run automatically) | — | MIT | free, local; needs Python 3.8+ | A new chat reads about 2,000 tokens instead of the whole old chat. |
| Maintenance | skill-ecosystem | lean | light: kit skill, loads by stage | Runs only when you type /skill-ecosystem: discover, audit, install, update and remove skills safely. | you type /skill-ecosystem | never runs on its own | MIT | free, local |  |

## Core (profile lean = default install, full = opt-in)

| Area | Name | Profile | Weight per session | What it does | Use when | Skip when | License | Cost / privacy | Note |
|---|---|---|---|---|---|---|---|---|---|
| Skills | [find-skills (skills CLI)](https://github.com/vercel-labs/skills) | lean | none | Search the open skills registry for a skill you need. | a task needs a capability you don't have | the catalog already covers it | MIT | free | Registry entries are third-party: read before installing. |
| Build & debug | [Superpowers](https://github.com/obra/superpowers) | lean | medium: 15 skills + session hook | Planning, test-first, systematic debugging, subagent-driven development and review workflows. | large multi-step builds | small tasks (kit-build covers them) | MIT | free; adds a short instruction each session | Leads the planning stage. |
| Requirements | [Matt Pocock skills](https://github.com/mattpocock/skills) | full | heavy: 40 skills | Specs, domain modeling, grilling a plan, triage, turning ideas into tickets. | unclear requirements; turning an idea into a spec or tasks | trivial edits | MIT | free | Leads the requirements stage. |
| Build & debug | [Agent Skills (Addy Osmani)](https://github.com/addyosmani/agent-skills) | full | heavy: 26 skills | 26 production engineering skills: spec-driven development, code review, testing, performance, shipping. | engineering stages that kit-build hands off: reviews, performance, launch | small edits | MIT | free | Install the full set or pick with --skill. |
| Build & debug | [Karpathy guidelines](https://github.com/multica-ai/andrej-karpathy-skills) | lean | light: 1 skill | Short rules against common AI coding mistakes: state assumptions, keep it simple, surgical changes, verifiable goals. | every coding session | — | none stated (link only) | free | Leads coding style together with Ponytail. |
| Build & debug | [Ponytail](https://github.com/DietrichGebert/ponytail) | lean | light: 6 skills + prompt hook | Lazy-senior-dev mode: the smallest change that fully solves the task, and a short reply. | every coding task | — | MIT | free; hooks on each prompt | Leads coding style together with Karpathy. |
| Everything | [ECC (minimal hook mode)](https://github.com/affaan-m/ECC) | full | very heavy: ~412 skills, 71 agents | Large harness: 400+ skills, 70+ agents, language reviewers, build fixers, commands. | language-specific reviews and build fixes; long-running workflows | — | MIT | free; large skill list adds context to every session | Use the minimal hook profile: the standard one asks for confirmations on many file writes. |
| Build & debug | [Elephant/Goldfish commands](https://github.com/vshvedov/elephant-goldfish) | full | none until called | Six slash commands for a fresh second opinion: question, brainstorm, PRD, fix-bug, new-feature, pre-commit review. | risky changes or when a second view is worth extra tokens | routine edits | MIT | free; only runs when called |  |
| Writing & publishing | [watermarks-remover: clean-user-facing-text](https://github.com/guillaumemeyer/watermarks-remover) | lean | light: 2 skills + write hook | Audits invisible Unicode and polishes prose while keeping facts, meaning, code and required disclosures. | final pass on everything people read | code-only changes | MIT | free; its hook checks files Claude writes (check mode) | kit-writing uses this skill. The same plugin's remove-ai-marks skill is listed under Extras. |
| Answers | [I have ADHD (i-have-adhd)](https://github.com/ayghri/i-have-adhd) | lean | light: 1 skill | Makes Claude put the answer first: no preamble, short scannable replies, clear next step. | every session | — | MIT | free; saves output tokens | Shapes chat replies; written deliverables still go through kit-writing. |
| Library docs | [Context7](https://github.com/upstash/context7) | lean | light: MCP tools | Current, version-correct library documentation. | unfamiliar or fast-moving library APIs | standard library and stable APIs | MIT | free tier; sends library names and queries to Upstash |  |
| Security | [gitleaks](https://github.com/gitleaks/gitleaks) | lean | none | Finds leaked passwords and keys in files and git history, offline. | before any commit or push | — | MIT | free, offline |  |
| Security | [OSV-Scanner](https://github.com/google/osv-scanner) | lean | none | Finds dependencies with known vulnerabilities. | before releases and after dependency changes | — | Apache-2.0 | free; sends package names and versions to api.osv.dev |  |
| GitHub | [GitHub CLI (gh)](https://cli.github.com) | lean | none | Repos, PRs, issues and releases from the terminal. | any GitHub work | — | MIT | free; you sign in yourself |  |

## Token savers and routing (profile lean = default, full = opt-in)

| Area | Name | Profile | Weight per session | What it does | Use when | Skip when | License | Cost / privacy | Note |
|---|---|---|---|---|---|---|---|---|---|
| Tokens & routing | [RTK (Rust Token Killer)](https://github.com/rtk-ai/rtk) | lean | none: command hook, saves tokens | Filters noisy command output (git, tests, builds, logs) before Claude reads it. | every session with shell commands | — | Apache-2.0 | free, local; adds a command hook | Claims 60-90% savings on common commands; run 'rtk gain' to see yours. Install from rtk-ai only: another crate is also named rtk. |
| Tokens & routing | [Graphify](https://github.com/Graphify-Labs/graphify) | full | light: 1 skill | Turns a codebase or documents into a knowledge graph, so Claude reads a map instead of every file. | medium or large codebases | small projects | Apache-2.0 | free, local | Install the CLI (uv tool install graphifyy). The Claude plugin form, new in 0.9.125, adds hooks on every Read, Glob, Grep and Bash call. |
| Tokens & routing | [omnitrix](https://github.com/MdHashim1011/omnitrix) | full | light: MCP tools | Lets Claude hand bulk work (drafts, tests, reading) to other AI accounts you already pay for, then checks and rates the results. | you have other AI accounts or local models | you only use Claude | Apache-2.0 | free; uses your own accounts' quotas | By the kit's author. Early version: local models need a GPU that fits them. |
| Tokens & routing | [ccusage](https://github.com/ccusage/ccusage) | lean | none | Shows your Claude Code token and cost use from local logs, by day, session or model. | checking where credits go | — | MIT | free, local, no network |  |
| Tokens & routing | [Built-in /compact and /clear](https://code.claude.com/docs) | lean | light | Shrink or reset the conversation context. | long sessions; switching to an unrelated task | — | — | free |  |
| Tokens & routing | Kit routing | lean | light | Each kit skill loads only for its stage, and detail files load only when needed. | always on | — | MIT | free |  |
| Tokens & routing | [Caveman](https://github.com/JuliusBrussee/caveman) | full | light: rules ~1,160 tokens | Shorter answers and input compression, with switchable levels. | chat and status replies | files and published text (kit-writing handles those) | Apache-2.0 | free; its rules cost about 1,160 input tokens | Its own numbers: about 3% shorter than 'answer concisely' in default mode, 35% in ultra mode. |

## Real-time info and research

| Area | Name | Profile | Weight per session | What it does | Use when | Skip when | License | Cost / privacy | Note |
|---|---|---|---|---|---|---|---|---|---|
| Real-time info | [last30days](https://github.com/mvanhorn/last30days-skill) | ask | light | Researches any topic across Reddit, X, YouTube, Hacker News, Polymarket and the web from the last 30 days. | news, trends, what people are saying now | timeless questions | MIT | free; some sources need API keys you add yourself |  |
| Real-time info | [Agent Reach](https://github.com/Panniantong/Agent-Reach) | ask | light | Reads and searches social and web platforms: X, Reddit, YouTube, GitHub, LinkedIn jobs, Bilibili, RSS and more. | reading social media or platform content | anything you can answer from docs | MIT | free; login-only sites reuse a copy of that site's login from your Chrome | Use a secondary account for logged-in sites, and respect each platform's terms. |

## Self-improvement (free)

| Area | Name | Profile | Weight per session | What it does | Use when | Skip when | License | Cost / privacy | Note |
|---|---|---|---|---|---|---|---|---|---|
| Self-improvement | [Keep your session history](https://code.claude.com/docs) | ask | light | Raise Claude Code's 30-day session cleanup so history-based tools have more to learn from. | you plan to use Improve System or /skill-ecosystem learn | — | — | free; sessions stay on your disk longer |  |

## Packs (only for matching projects)

| Area | Name | Profile | Weight per session | What it does | Use when | Skip when | License | Cost / privacy | Note |
|---|---|---|---|---|---|---|---|---|---|
| Design & UI | [Impeccable](https://github.com/pbakaus/impeccable) | ask | heavy: 27 skills | Design toolkit with 20+ commands (critique, audit, polish, typeset...). | design-heavy products | if kit-design alone is enough | Apache-2.0 | free; downloads a helper binary on first run |  |
| Design & UI | [UI/UX Pro Max](https://github.com/nextlevelbuilder/ui-ux-pro-max-skill) | ask | medium: 13 skills | Searchable database: styles, palettes, font pairs, UX rules, 22 stacks. | choosing palettes, fonts or stack-specific UI rules | non-visual work | MIT | free, local Python | kit-design uses its search tool if present. |
| Design & UI | [Hallmark](https://github.com/Nutlope/hallmark) | ask | light: 1 skill | Themes, page anatomies and a linter for new marketing pages. | new landing or marketing pages | existing designs | MIT | free; optional Together AI key for images |  |
| Design & UI | [Taste skill](https://github.com/Leonxlnx/taste-skill) | ask | light | Art direction for websites: researched directions, a no-slop house style and a look-and-fix loop. | landing pages, marketing sites, portfolios | app internals and non-visual work | MIT | free |  |
| Design & UI | [Apple HIG skills (hig-doctor)](https://github.com/raintree-technology/hig-doctor) | ask | light | Apple Human Interface Guidelines as skills, plus a checker. | iOS, iPadOS, macOS apps | web or Android-only projects | MIT | free |  |
| Backend & cloud | [Supabase agent skills](https://github.com/supabase/agent-skills) | ask | light: 2 skills | Postgres, auth, RLS and Supabase best practices. | Supabase or Postgres backends | other databases | MIT | free |  |
| Backend & cloud | [Cloudflare skills](https://github.com/cloudflare/skills) | ask | heavy: 24 skills | Workers, D1, R2, KV and deployment. | Cloudflare deployments | other clouds | Apache-2.0 | free |  |
| AI & data | [Gemini API skills](https://github.com/google-gemini/gemini-skills) | ask | light: 4 skills | Building with the Gemini API. | projects using Gemini | everything else | Apache-2.0 | free skills; the Gemini API has a free tier |  |
| AI & data | [NVIDIA skills](https://github.com/NVIDIA/skills) | ask | light | NVIDIA AI deployment workflows. | NVIDIA GPU or NIM deployments | everything else (large repo: pick single skills) | Apache-2.0 | free |  |
| AI & data | [Anthropic mcp-builder](https://github.com/anthropics/skills) | ask | light | Guide for building MCP servers. | writing an MCP server | everything else | Apache-2.0 | free |  |
| Documents | [Anthropic document skills (docx, pdf, pptx, xlsx)](https://github.com/anthropics/skills) | ask | light | Create and edit Word, PDF, PowerPoint and Excel files. | you need real document files | plain Markdown output | source-available (not open source) | free | Link only, never copied. |
| Testing | [Playwright MCP](https://github.com/microsoft/playwright-mcp) | ask | light | Drives a real browser for web testing. | web UIs that need browser checks | non-web projects | Apache-2.0 | free, local browser |  |

## Optional

| Area | Name | Profile | Weight per session | What it does | Use when | Skip when | License | Cost / privacy | Note |
|---|---|---|---|---|---|---|---|---|---|
| Security | [Cloudflare security-audit](https://github.com/cloudflare/security-audit-skill) | ask | light | Full multi-phase audit with machine-readable findings. | formal audits of a whole codebase | quick reviews (kit-security) | MIT | free, local |  |
| GitHub | [GitHub MCP server](https://github.com/github/github-mcp-server) | ask | light | GitHub API as MCP tools. | you prefer MCP tools over gh | gh already covers it | MIT | needs GitHub sign-in | 2.3.0 adds tools that change security alerts and asks for confirmation only before deletes. |
| Writing & publishing | [Humanizer / Stop Slop](https://github.com/blader/humanizer) | ask | light | Earlier AI-pattern checklists. | only if you don't use the MdH Advanced Humanizer | with the MdH Advanced Humanizer installed (same job) | MIT | free | Their ideas are already in the MdH Advanced Humanizer. |

## Opt-in extras (read the note first)

| Area | Name | Profile | Weight per session | What it does | Use when | Skip when | License | Cost / privacy | Note |
|---|---|---|---|---|---|---|---|---|---|
| Memory | [claude-mem](https://github.com/thedotmack/claude-mem) | ask | light | Automatic cross-session memory with a background worker and local database. | you want automatic memory beyond CLAUDE.md | if you rely on Claude Code's built-in memory | Apache-2.0 | free; local worker; adds context each session | Overlaps the built-in memory; keep only one memory system. |
| Credits | [Headroom](https://github.com/headroomlabs-ai/headroom) | ask | light | Compresses tool output, logs and files before they reach the model, through a local proxy. | heavy tool output (logs, big files) | if you don't want a proxy in front of Claude | Apache-2.0 | free; all Claude traffic passes through the local proxy | Claims about 20% fewer tokens. |
| Browser | [Obscura](https://github.com/h4ckf0r0day/obscura) | ask | light | Fast Rust headless browser with a CDP interface and an MCP server; includes a stealth mode. | fast headless browsing or scraping you are allowed to do | sites whose terms forbid automation | Apache-2.0 | free; prebuilt binary | Respect each site's terms; don't use the stealth mode to get around blocks. |
| Writing & publishing | [watermarks-remover: remove-ai-marks](https://github.com/guillaumemeyer/watermarks-remover) | ask | light | Strips Content Credentials (C2PA), file metadata and AI watermark marks from files you own. | privacy cleanup of your own files' metadata | academic or other work where AI use must be disclosed | MIT | needs its local service running | Not run automatically by the kit. |
| Review & ship | [GStack](https://github.com/garrytan/gstack) | ask | very heavy: 63 skills + 12 hooks | A small engineering team as slash commands: idea check (/office-hours), plan review, diff review, browser QA (/qa) and PR shipping, plus a guard that stops destructive shell commands. | shipping web apps where browser QA and a destructive-command guard are worth the weight | small or non-web projects; if Superpowers and kit-build already cover your planning and review | MIT | free; telemetry off unless you opt in; the update check and outside reviews (code sent to Codex or Claude under your login) are on by default, each turns off with one setting | Setup clones the 86 MiB repo, builds tools with Bun, downloads Playwright Chromium and registers 12 hooks in your settings.json. Its planning overlaps Superpowers: pick one lead per stage. |

## Researched and not recommended

| Name | Why not |
|---|---|
| [Improve System (BuildPartner)](https://github.com/austinmarchese/buildpartner-plugin) | Not free: paid after a free tier, needs an account, sends usage data. Free alternative: /skill-ecosystem learn. |
| [Harness 2 (Google Research)](https://github.com/google-research/harness2) | Not free to use: its benchmarks need paid model access. Research software that drives OpenCode or Codex, not Claude Code. |
| [TruffleHog (default use)](https://github.com/trufflesecurity/trufflehog) | gitleaks does the job offline. |
| [token-optimizer-mcp and similar proxies](https://github.com/ooples/token-optimizer-mcp) | Small projects with bold claims; Headroom covers this if you want it. |
| [Mega-bundles (hundreds of skills at once)](https://github.com/hesreallyhim/awesome-claude-code) | Lists are good for discovery; install from them selectively. |

## Install commands

| Name | Last reviewed | Install |
|---|---|---|
| project-preflight | 0.6.3 | `claude plugin marketplace add MdHashim1011/claude-starter-kit && claude plugin install starter-kit@claude-starter-kit --scope user` |
| kit-build | 0.6.3 | `claude plugin marketplace add MdHashim1011/claude-starter-kit && claude plugin install starter-kit@claude-starter-kit --scope user` |
| kit-design | 0.6.3 | `claude plugin marketplace add MdHashim1011/claude-starter-kit && claude plugin install starter-kit@claude-starter-kit --scope user` |
| kit-security | 0.6.3 | `claude plugin marketplace add MdHashim1011/claude-starter-kit && claude plugin install starter-kit@claude-starter-kit --scope user` |
| kit-writing | 0.6.3 | `claude plugin marketplace add MdHashim1011/claude-starter-kit && claude plugin install starter-kit@claude-starter-kit --scope user` |
| MdH Advanced Humanizer | 2.22.0 | `claude plugin marketplace add MdHashim1011/claude-starter-kit && claude plugin install mdh-advanced-humanizer@claude-starter-kit --scope user` |
| kit-handoff (context gauge) | 0.6.3 | `claude plugin marketplace add MdHashim1011/claude-starter-kit && claude plugin install starter-kit@claude-starter-kit --scope user` |
| skill-ecosystem | 0.6.3 | `claude plugin marketplace add MdHashim1011/claude-starter-kit && claude plugin install starter-kit@claude-starter-kit --scope user` |
| find-skills (skills CLI) | latest | `npx skills@latest find <topic>` |
| Superpowers | 7.0.2 | `claude plugin marketplace add obra/superpowers-marketplace && claude plugin install superpowers@superpowers-marketplace --scope user` |
| Matt Pocock skills | latest | `claude plugin marketplace add anthropics/claude-plugins-official && claude plugin install mattpocock-skills@claude-plugins-official --scope user  (or: npx skills@latest add mattpocock/skills)` |
| Agent Skills (Addy Osmani) | latest | `npx skills add addyosmani/agent-skills` |
| Karpathy guidelines | latest | `claude plugin marketplace add forrestchang/andrej-karpathy-skills && claude plugin install andrej-karpathy-skills@karpathy-skills --scope user` |
| Ponytail | 5.3.3 | `claude plugin marketplace add DietrichGebert/ponytail && claude plugin install ponytail@ponytail --scope user` |
| ECC (minimal hook mode) | 2.2.3 | `claude plugin marketplace add affaan-m/ECC && claude plugin install ecc@ecc --scope user, then set hook_profile to minimal (see START-HERE.md)` |
| Elephant/Goldfish commands | 56e265c0 | `see START-HERE.md (copy 6 files from the repo to ~/.claude/commands)` |
| watermarks-remover: clean-user-facing-text | 0.7.0 | `claude plugin marketplace add guillaumemeyer/watermarks-remover && claude plugin install watermarks-remover@watermarks-remover --scope user` |
| I have ADHD (i-have-adhd) | latest | `claude plugin marketplace add ayghri/i-have-adhd && claude plugin install i-have-adhd@i-have-adhd --scope user` |
| Context7 | hosted | `claude mcp add --transport http context7 https://mcp.context7.com/mcp` |
| gitleaks | 8.30.1 | `winget install --id Gitleaks.Gitleaks  (macOS: brew install gitleaks)` |
| OSV-Scanner | 2.7.1 | `winget install --id Google.OSVScanner  (macOS: brew install osv-scanner)` |
| GitHub CLI (gh) | latest | `winget install --id GitHub.cli  (macOS: brew install gh), then gh auth login` |
| Impeccable | 4.10.0 | `npx skills add pbakaus/impeccable` |
| UI/UX Pro Max | 2.15.0 | `npx skills add nextlevelbuilder/ui-ux-pro-max-skill` |
| Hallmark | 2.0.0 | `claude plugin marketplace add Nutlope/hallmark && claude plugin install hallmark@hallmark --scope user` |
| Taste skill | latest | `claude plugin marketplace add Leonxlnx/taste-skill && claude plugin install taste-skill@taste-skill --scope user` |
| Apple HIG skills (hig-doctor) | a0f1e4ec | `see the repo README (copy the skills you need)` |
| Supabase agent skills | c9be0e93 | `npx skills add supabase/agent-skills` |
| Cloudflare skills | 5108325e | `npx skills add cloudflare/skills` |
| Gemini API skills | c4d0c62c | `npx skills add google-gemini/gemini-skills` |
| NVIDIA skills | 98730184 | `see the repo README` |
| Anthropic mcp-builder | e4bb5d96 | `claude plugin marketplace add anthropics/skills && claude plugin install example-skills@anthropic-agent-skills --scope user` |
| Anthropic document skills (docx, pdf, pptx, xlsx) | e4bb5d96 | `claude plugin marketplace add anthropics/skills && claude plugin install document-skills@anthropic-agent-skills --scope user` |
| Playwright MCP | 0.0.86 | `claude mcp add playwright -- npx -y @playwright/mcp@latest` |
| Cloudflare security-audit | c1c8a8c1 | `npx skills add https://github.com/cloudflare/security-audit-skill --skill security-audit` |
| GitHub MCP server | 2.3.0 | `claude mcp add --transport http github https://api.githubcopilot.com/mcp/` |
| Humanizer / Stop Slop | latest | `npx skills add blader/humanizer ; npx skills add hardikpandya/stop-slop` |
| RTK (Rust Token Killer) | 1.3.0 | `winget install rtk-ai.rtk  (macOS: brew install rtk), then rtk init -g` |
| Graphify | 0.9.125 | `see the repo README` |
| omnitrix | 0.8.21 | `npm install -g https://github.com/MdHashim1011/omnitrix/releases/latest/download/omnitrix.tgz && omnitrix init && omnitrix setup-claude` |
| ccusage | latest | `npx ccusage@latest` |
| Built-in /compact and /clear | built-in | `built into Claude Code` |
| Kit routing | 0.6.3 | `claude plugin marketplace add MdHashim1011/claude-starter-kit && claude plugin install starter-kit@claude-starter-kit --scope user` |
| last30days | 4.9.0 | `claude plugin marketplace add mvanhorn/last30days-skill && claude plugin install last30days@last30days-skill --scope user` |
| Agent Reach | latest | `ask Claude to install it from github.com/Panniantong/Agent-Reach after reading docs/install.md; do not use the PyPI package of the same name` |
| Keep your session history | built-in | `set "cleanupPeriodDays": 3650 in ~/.claude/settings.json (never 0)` |
| claude-mem | latest | `claude plugin marketplace add thedotmack/claude-mem && claude plugin install claude-mem@thedotmack --scope user` |
| Caveman | latest | `claude plugin marketplace add JuliusBrussee/caveman && claude plugin install caveman@caveman` |
| Headroom | latest | `uv tool install --python 3.13 "headroom-ai[all]"` |
| Obscura | latest | `download the release for your OS from the repo's Releases page` |
| watermarks-remover: remove-ai-marks | 0.7.0 | `same plugin as clean-user-facing-text` |
| GStack | 1.106.5.0 | `claude plugin marketplace add garrytan/gstack && claude plugin install gstack@gstack --scope user, then run /gstack:gstack-setup (needs Git, Bun 1.4.2+, and on Windows Git Bash and Node.js)` |

START-HERE.md installs the latest official release of each item and shows its version first. "Last reviewed" is the version the kit's author read; START-HERE flags anything newer (or reviewed as "latest") with what changed and installs it only on your yes. A weekly job (tools/check_updates.py) lists what changed upstream in UPDATES.md.
