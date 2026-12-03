#!/usr/bin/env python3
"""Single source of truth for CATALOG.md and catalog.json.
Edit ITEMS, then run from the repo root: python -I tools/build_catalog.py
Tiers: kit (this repo), core (installed for everyone), pack (only for matching projects),
       optional (situational), saver (credit and token savers), extra (opt-in, read the note first),
       avoid (researched and not recommended).
"""
import json
from pathlib import Path

VERIFIED = "2026-12-02"
ROOT = Path(__file__).resolve().parent.parent
MKT = "claude plugin marketplace add MdHashim1011/claude-starter-kit"
KIT = MKT + " && claude plugin install starter-kit@claude-starter-kit --scope user"
MDH = MKT + " && claude plugin install mdh-advanced-humanizer@claude-starter-kit --scope user"

# category, name, tier, what, use_when, skip_when, install, source, reviewed, license, cost_privacy, note
ITEMS = [
 # ---------- this repo ----------
 ("Start & plan", "project-preflight", "kit", "Asks once, picks only the skills a new project needs, writes a short plan, then waits for your go-ahead.",
  "starting any new project, app, site or tool", "questions; edits inside an existing project", KIT, "this repo", "0.6.2", "MIT", "free, local", ""),
 ("Build & debug", "kit-build", "kit", "Coding workflow sized to the task: smallest complete change, test-first for real logic, root-cause debugging, verify before saying done.",
  "any code change", "pure questions; visual design; security reviews", KIT, "this repo", "0.6.2", "MIT", "free, local", "Built from Superpowers, Ponytail, Karpathy guidelines, Matt Pocock skills."),
 ("Design & UI", "kit-design", "kit", "One design workflow: read the project, ask once, pick a mode, plan a direction that avoids the generic AI look, build on a strict quality floor, check once.",
  "anything users see: pages, app screens, components, mobile UI", "backend or data work; a fully specified one-line style fix", KIT, "this repo", "0.6.2", "MIT", "free, local", "Built from Impeccable, UI/UX Pro Max, Hallmark, frontend-design, taste-skill, Apple HIG."),
 ("Security", "kit-security", "kit", "Security review: secrets and dependency scan, attack-class checklist, findings with real impact and calibrated severity.",
  "auth, input, files, payments, tokens, personal data, or before any deploy or public push", "ordinary edits that touch none of those", KIT, "this repo", "0.6.2", "MIT", "free; OSV sends package names to osv.dev", "Built from Cloudflare security-audit and OWASP."),
 ("Writing & publishing", "kit-writing", "kit", "Final writing pass for everything people read: the MdH Advanced Humanizer writes, clean-user-facing-text cleans.",
  "READMEs, docs, GitHub text, posts, emails, reports", "code; text kept verbatim", KIT, "this repo", "0.6.2", "MIT", "free, local", "Falls back to built-in rules if the two writing skills are missing."),
 ("Writing & publishing", "MdH Advanced Humanizer", "kit", "Writes and rewrites any text so it reads like a careful person wrote it for one reader, keeping every fact, number, citation and the writer's voice. Citation formatting, voice profile, word-count and meaning-loss checks.",
  "any writing or editing", "code", MDH, "this repo", "2.22.0", "MIT", "free; DOI lookups go to doi.org only when you give a DOI", "By the kit's author. Checks how machine-like a text is before editing, cleans hidden characters, keeps disclosures; promises no detector result."),
 ("Context & handoff", "kit-handoff (context gauge)", "kit", "Shows how full the chat is on every message, keeps a small HANDOFF.md up to date, and hands off to a fresh chat before compaction; the new chat picks it up automatically.",
  "every session (hooks run automatically)", "—", KIT, "this repo", "0.6.2", "MIT", "free, local; needs Python 3.8+", "A new chat reads about 2,000 tokens instead of the whole old chat."),
 ("Maintenance", "skill-ecosystem", "kit", "Runs only when you type /skill-ecosystem: discover, audit, install, update and remove skills safely.",
  "you type /skill-ecosystem", "never runs on its own", KIT, "this repo", "0.6.2", "MIT", "free, local", ""),
 # ---------- core ----------
 ("Skills", "find-skills (skills CLI)", "core", "Search the open skills registry for a skill you need.",
  "a task needs a capability you don't have", "the catalog already covers it", "npx skills@latest find <topic>", "https://github.com/vercel-labs/skills", "latest", "MIT", "free", "Registry entries are third-party: read before installing."),
 ("Build & debug", "Superpowers", "core", "Planning, test-first, systematic debugging, subagent-driven development and review workflows.",
  "large multi-step builds", "small tasks (kit-build covers them)",
  "claude plugin marketplace add obra/superpowers-marketplace && claude plugin install superpowers@superpowers-marketplace --scope user",
  "https://github.com/obra/superpowers", "7.0.2", "MIT", "free; adds a short instruction each session", "Leads the planning stage."),
 ("Requirements", "Matt Pocock skills", "core", "Specs, domain modeling, grilling a plan, triage, turning ideas into tickets.",
  "unclear requirements; turning an idea into a spec or tasks", "trivial edits",
  "claude plugin marketplace add anthropics/claude-plugins-official && claude plugin install mattpocock-skills@claude-plugins-official --scope user  (or: npx skills@latest add mattpocock/skills)", "https://github.com/mattpocock/skills", "latest", "MIT", "free", "Leads the requirements stage."),
 ("Build & debug", "Agent Skills (Addy Osmani)", "core", "26 production engineering skills: spec-driven development, code review, testing, performance, shipping.",
  "engineering stages that kit-build hands off: reviews, performance, launch", "small edits",
  "npx skills add addyosmani/agent-skills", "https://github.com/addyosmani/agent-skills", "latest", "MIT", "free", "Install the full set or pick with --skill."),
 ("Build & debug", "Karpathy guidelines", "core", "Short rules against common AI coding mistakes: state assumptions, keep it simple, surgical changes, verifiable goals.",
  "every coding session", "—",
  "claude plugin marketplace add forrestchang/andrej-karpathy-skills && claude plugin install andrej-karpathy-skills@karpathy-skills --scope user",
  "https://github.com/multica-ai/andrej-karpathy-skills", "latest", "none stated (link only)", "free", "Leads coding style together with Ponytail."),
 ("Build & debug", "Ponytail", "core", "Lazy-senior-dev mode: the smallest change that fully solves the task, and a short reply.",
  "every coding task", "—", "claude plugin marketplace add DietrichGebert/ponytail && claude plugin install ponytail@ponytail --scope user",
  "https://github.com/DietrichGebert/ponytail", "5.3.3", "MIT", "free; hooks on each prompt", "Leads coding style together with Karpathy."),
 ("Everything", "ECC (minimal hook mode)", "core", "Large harness: 400+ skills, 70+ agents, language reviewers, build fixers, commands.",
  "language-specific reviews and build fixes; long-running workflows", "—",
  "claude plugin marketplace add affaan-m/ECC && claude plugin install ecc@ecc --scope user, then set hook_profile to minimal (see START-HERE.md)",
  "https://github.com/affaan-m/ECC", "2.2.3", "MIT", "free; large skill list adds context to every session", "Use the minimal hook profile: the standard one asks for confirmations on many file writes."),
 ("Build & debug", "Elephant/Goldfish commands", "core", "Six slash commands for a fresh second opinion: question, brainstorm, PRD, fix-bug, new-feature, pre-commit review.",
  "risky changes or when a second view is worth extra tokens", "routine edits",
  "see START-HERE.md (copy 6 files from the repo to ~/.claude/commands)", "https://github.com/vshvedov/elephant-goldfish", "56e265c0", "MIT", "free; only runs when called", ""),
 ("Writing & publishing", "watermarks-remover: clean-user-facing-text", "core", "Audits invisible Unicode and polishes prose while keeping facts, meaning, code and required disclosures.",
  "final pass on everything people read", "code-only changes",
  "claude plugin marketplace add guillaumemeyer/watermarks-remover && claude plugin install watermarks-remover@watermarks-remover --scope user",
  "https://github.com/guillaumemeyer/watermarks-remover", "0.7.0", "MIT", "free; its hook checks files Claude writes (check mode)", "kit-writing uses this skill. The same plugin's remove-ai-marks skill is listed under Extras."),
 ("Answers", "I have ADHD (i-have-adhd)", "core", "Makes Claude put the answer first: no preamble, short scannable replies, clear next step.",
  "every session", "—", "claude plugin marketplace add ayghri/i-have-adhd && claude plugin install i-have-adhd@i-have-adhd --scope user",
  "https://github.com/ayghri/i-have-adhd", "latest", "MIT", "free; saves output tokens", "Shapes chat replies; written deliverables still go through kit-writing."),
 ("Library docs", "Context7", "core", "Current, version-correct library documentation.",
  "unfamiliar or fast-moving library APIs", "standard library and stable APIs",
  "claude mcp add --transport http context7 https://mcp.context7.com/mcp", "https://github.com/upstash/context7", "hosted", "MIT", "free tier; sends library names and queries to Upstash", ""),
 ("Security", "gitleaks", "core", "Finds leaked passwords and keys in files and git history, offline.",
  "before any commit or push", "—", "winget install --id Gitleaks.Gitleaks  (macOS: brew install gitleaks)",
  "https://github.com/gitleaks/gitleaks", "8.30.1", "MIT", "free, offline", ""),
 ("Security", "OSV-Scanner", "core", "Finds dependencies with known vulnerabilities.",
  "before releases and after dependency changes", "—", "winget install --id Google.OSVScanner  (macOS: brew install osv-scanner)",
  "https://github.com/google/osv-scanner", "2.7.1", "Apache-2.0", "free; sends package names and versions to api.osv.dev", ""),
 ("GitHub", "GitHub CLI (gh)", "core", "Repos, PRs, issues and releases from the terminal.",
  "any GitHub work", "—", "winget install --id GitHub.cli  (macOS: brew install gh), then gh auth login", "https://cli.github.com", "latest", "MIT", "free; you sign in yourself", ""),
 # ---------- packs ----------
 ("Design & UI", "Impeccable", "pack", "Design toolkit with 20+ commands (critique, audit, polish, typeset...).",
  "design-heavy products", "if kit-design alone is enough", "npx skills add pbakaus/impeccable", "https://github.com/pbakaus/impeccable", "4.10.0", "Apache-2.0", "free; downloads a helper binary on first run", ""),
 ("Design & UI", "UI/UX Pro Max", "pack", "Searchable database: styles, palettes, font pairs, UX rules, 22 stacks.",
  "choosing palettes, fonts or stack-specific UI rules", "non-visual work", "npx skills add nextlevelbuilder/ui-ux-pro-max-skill",
  "https://github.com/nextlevelbuilder/ui-ux-pro-max-skill", "2.15.0", "MIT", "free, local Python", "kit-design uses its search tool if present."),
 ("Design & UI", "Hallmark", "pack", "Themes, page anatomies and a linter for new marketing pages.",
  "new landing or marketing pages", "existing designs", "claude plugin marketplace add Nutlope/hallmark && claude plugin install hallmark@hallmark --scope user",
  "https://github.com/Nutlope/hallmark", "2.0.0", "MIT", "free; optional Together AI key for images", ""),
 ("Design & UI", "Taste skill", "pack", "Art direction for websites: researched directions, a no-slop house style and a look-and-fix loop.",
  "landing pages, marketing sites, portfolios", "app internals and non-visual work",
  "claude plugin marketplace add Leonxlnx/taste-skill && claude plugin install taste-skill@taste-skill --scope user", "https://github.com/Leonxlnx/taste-skill", "latest", "MIT", "free", ""),
 ("Design & UI", "Apple HIG skills (hig-doctor)", "pack", "Apple Human Interface Guidelines as skills, plus a checker.",
  "iOS, iPadOS, macOS apps", "web or Android-only projects", "see the repo README (copy the skills you need)",
  "https://github.com/raintree-technology/hig-doctor", "a0f1e4ec", "MIT", "free", ""),
 ("Backend & cloud", "Supabase agent skills", "pack", "Postgres, auth, RLS and Supabase best practices.", "Supabase or Postgres backends", "other databases",
  "npx skills add supabase/agent-skills", "https://github.com/supabase/agent-skills", "c9be0e93", "MIT", "free", ""),
 ("Backend & cloud", "Cloudflare skills", "pack", "Workers, D1, R2, KV and deployment.", "Cloudflare deployments", "other clouds",
  "npx skills add cloudflare/skills", "https://github.com/cloudflare/skills", "5108325e", "Apache-2.0", "free", ""),
 ("AI & data", "Gemini API skills", "pack", "Building with the Gemini API.", "projects using Gemini", "everything else",
  "npx skills add google-gemini/gemini-skills", "https://github.com/google-gemini/gemini-skills", "c4d0c62c", "Apache-2.0", "free skills; the Gemini API has a free tier", ""),
 ("AI & data", "NVIDIA skills", "pack", "NVIDIA AI deployment workflows.", "NVIDIA GPU or NIM deployments", "everything else (large repo: pick single skills)",
  "see the repo README", "https://github.com/NVIDIA/skills", "98730184", "Apache-2.0", "free", ""),
 ("AI & data", "Anthropic mcp-builder", "pack", "Guide for building MCP servers.", "writing an MCP server", "everything else",
  "claude plugin marketplace add anthropics/skills && claude plugin install example-skills@anthropic-agent-skills --scope user", "https://github.com/anthropics/skills", "e4bb5d96", "Apache-2.0", "free", ""),
 ("Documents", "Anthropic document skills (docx, pdf, pptx, xlsx)", "pack", "Create and edit Word, PDF, PowerPoint and Excel files.", "you need real document files", "plain Markdown output",
  "claude plugin marketplace add anthropics/skills && claude plugin install document-skills@anthropic-agent-skills --scope user", "https://github.com/anthropics/skills", "e4bb5d96",
  "source-available (not open source)", "free", "Link only, never copied."),
 ("Testing", "Playwright MCP", "pack", "Drives a real browser for web testing.", "web UIs that need browser checks", "non-web projects",
  "claude mcp add playwright -- npx -y @playwright/mcp@latest", "https://github.com/microsoft/playwright-mcp", "0.0.86", "Apache-2.0", "free, local browser", ""),
 # ---------- optional ----------
 ("Security", "Cloudflare security-audit", "optional", "Full multi-phase audit with machine-readable findings.", "formal audits of a whole codebase", "quick reviews (kit-security)",
  "npx skills add https://github.com/cloudflare/security-audit-skill --skill security-audit", "https://github.com/cloudflare/security-audit-skill", "c1c8a8c1", "MIT", "free, local", ""),
 ("GitHub", "GitHub MCP server", "optional", "GitHub API as MCP tools.", "you prefer MCP tools over gh", "gh already covers it",
  "claude mcp add --transport http github https://api.githubcopilot.com/mcp/", "https://github.com/github/github-mcp-server", "2.3.0", "MIT", "needs GitHub sign-in", "2.3.0 adds tools that change security alerts and asks for confirmation only before deletes."),
 ("Writing & publishing", "Humanizer / Stop Slop", "optional", "Earlier AI-pattern checklists.", "only if you don't use the MdH Advanced Humanizer", "with the MdH Advanced Humanizer installed (same job)",
  "npx skills add blader/humanizer ; npx skills add hardikpandya/stop-slop", "https://github.com/blader/humanizer", "latest", "MIT", "free", "Their ideas are already in the MdH Advanced Humanizer."),
 # ---------- credit savers ----------
 ("Tokens & routing", "RTK (Rust Token Killer)", "saver", "Filters noisy command output (git, tests, builds, logs) before Claude reads it.",
  "every session with shell commands", "—", "winget install rtk-ai.rtk  (macOS: brew install rtk), then rtk init -g",
  "https://github.com/rtk-ai/rtk", "1.3.0", "Apache-2.0", "free, local; adds a command hook", "Claims 60-90% savings on common commands; run 'rtk gain' to see yours. Install from rtk-ai only: another crate is also named rtk."),
 ("Tokens & routing", "Graphify", "saver", "Turns a codebase or documents into a knowledge graph, so Claude reads a map instead of every file.",
  "medium or large codebases", "small projects", "see the repo README", "https://github.com/Graphify-Labs/graphify", "0.9.125", "Apache-2.0", "free, local", "Install the CLI (uv tool install graphifyy). The Claude plugin form, new in 0.9.125, adds hooks on every Read, Glob, Grep and Bash call."),
 ("Tokens & routing", "omnitrix", "saver", "Lets Claude hand bulk work (drafts, tests, reading) to other AI accounts you already pay for, then checks and rates the results.",
  "you have other AI accounts or local models", "you only use Claude",
  "npm install -g https://github.com/MdHashim1011/omnitrix/releases/latest/download/omnitrix.tgz && omnitrix init && omnitrix setup-claude",
  "https://github.com/MdHashim1011/omnitrix", "0.8.21", "Apache-2.0", "free; uses your own accounts' quotas", "By the kit's author. Early version: local models need a GPU that fits them."),
 ("Tokens & routing", "ccusage", "saver", "Shows your Claude Code token and cost use from local logs, by day, session or model.",
  "checking where credits go", "—", "npx ccusage@latest", "https://github.com/ccusage/ccusage", "latest", "MIT", "free, local, no network", ""),
 ("Tokens & routing", "Built-in /compact and /clear", "saver", "Shrink or reset the conversation context.",
  "long sessions; switching to an unrelated task", "—", "built into Claude Code", "https://code.claude.com/docs", "built-in", "—", "free", ""),
 ("Tokens & routing", "Kit routing", "saver", "Each kit skill loads only for its stage, and detail files load only when needed.",
  "always on", "—", KIT, "this repo", "0.6.2", "MIT", "free", ""),
 # ---------- real-time info ----------
 ("Real-time info", "last30days", "realtime", "Researches any topic across Reddit, X, YouTube, Hacker News, Polymarket and the web from the last 30 days.",
  "news, trends, what people are saying now", "timeless questions",
  "claude plugin marketplace add mvanhorn/last30days-skill && claude plugin install last30days@last30days-skill --scope user",
  "https://github.com/mvanhorn/last30days-skill", "4.9.0", "MIT", "free; some sources need API keys you add yourself", ""),
 ("Real-time info", "Agent Reach", "realtime", "Reads and searches social and web platforms: X, Reddit, YouTube, GitHub, LinkedIn jobs, Bilibili, RSS and more.",
  "reading social media or platform content", "anything you can answer from docs",
  "ask Claude to install it from github.com/Panniantong/Agent-Reach after reading docs/install.md; do not use the PyPI package of the same name",
  "https://github.com/Panniantong/Agent-Reach", "latest", "MIT", "free; login-only sites reuse a copy of that site's login from your Chrome",
  "Use a secondary account for logged-in sites, and respect each platform's terms."),
 # ---------- self-improvement ----------
 ("Self-improvement", "Keep your session history", "improve", "Raise Claude Code's 30-day session cleanup so history-based tools have more to learn from.",
  "you plan to use Improve System or /skill-ecosystem learn", "—", 'set "cleanupPeriodDays": 3650 in ~/.claude/settings.json (never 0)',
  "https://code.claude.com/docs", "built-in", "—", "free; sessions stay on your disk longer", ""),
 ("Self-improvement", "Improve System (BuildPartner)", "avoid", "Reads your past Claude Code sessions and suggests new skills, skill fixes and CLAUDE.md rules; you approve each change.",
  "after a few weeks of real use", "new users with little history",
  "claude plugin marketplace add austinmarchese/buildpartner-plugin && claude plugin install buildpartner@buildpartner, then /buildpartner:improve-system",
  "https://github.com/austinmarchese/buildpartner-plugin", "latest", "none stated", "free tier, then paid; needs an account; sends usage data to BuildPartner", "Not free: paid after a free tier, needs an account, sends usage data. Free alternative: /skill-ecosystem learn."),
 ("Self-improvement", "Harness 2 (Google Research)", "avoid", "Research framework that improves an agent's prompts, skills, memory and tools from its own results.",
  "experimenting with self-improving agents", "everyday Claude Code use",
  "Linux (or WSL) with Python 3.12 and uv: clone the repo, then uv pip install -e '.[render]' (see its README)",
  "https://github.com/google-research/harness2", "latest", "Apache-2.0", "free code; benchmarks need paid model access",
  "Not free to use: its benchmarks need paid model access. Research software that drives OpenCode or Codex, not Claude Code."),
 # ---------- opt-in extras ----------
 ("Memory", "claude-mem", "extra", "Automatic cross-session memory with a background worker and local database.",
  "you want automatic memory beyond CLAUDE.md", "if you rely on Claude Code's built-in memory",
  "claude plugin marketplace add thedotmack/claude-mem && claude plugin install claude-mem@thedotmack --scope user", "https://github.com/thedotmack/claude-mem", "latest", "Apache-2.0",
  "free; local worker; adds context each session", "Overlaps the built-in memory; keep only one memory system."),
 ("Tokens & routing", "Caveman", "saver", "Shorter answers and input compression, with switchable levels.",
  "chat and status replies", "files and published text (kit-writing handles those)",
  "claude plugin marketplace add JuliusBrussee/caveman && claude plugin install caveman@caveman", "https://github.com/JuliusBrussee/caveman", "latest", "Apache-2.0",
  "free; its rules cost about 1,160 input tokens", "Its own numbers: about 3% shorter than 'answer concisely' in default mode, 35% in ultra mode."),
 ("Credits", "Headroom", "extra", "Compresses tool output, logs and files before they reach the model, through a local proxy.",
  "heavy tool output (logs, big files)", "if you don't want a proxy in front of Claude",
  "uv tool install --python 3.13 \"headroom-ai[all]\"", "https://github.com/headroomlabs-ai/headroom", "latest", "Apache-2.0",
  "free; all Claude traffic passes through the local proxy", "Claims about 20% fewer tokens."),
 ("Browser", "Obscura", "extra", "Fast Rust headless browser with a CDP interface and an MCP server; includes a stealth mode.",
  "fast headless browsing or scraping you are allowed to do", "sites whose terms forbid automation",
  "download the release for your OS from the repo's Releases page", "https://github.com/h4ckf0r0day/obscura", "latest", "Apache-2.0",
  "free; prebuilt binary", "Respect each site's terms; don't use the stealth mode to get around blocks."),
 ("Writing & publishing", "watermarks-remover: remove-ai-marks", "extra", "Strips Content Credentials (C2PA), file metadata and AI watermark marks from files you own.",
  "privacy cleanup of your own files' metadata", "academic or other work where AI use must be disclosed",
  "same plugin as clean-user-facing-text", "https://github.com/guillaumemeyer/watermarks-remover", "0.7.0", "MIT",
  "needs its local service running", "Not run automatically by the kit."),
 ("Review & ship", "GStack", "extra", "A small engineering team as slash commands: idea check (/office-hours), plan review, diff review, browser QA (/qa) and PR shipping, plus a guard that stops destructive shell commands.",
  "shipping web apps where browser QA and a destructive-command guard are worth the weight", "small or non-web projects; if Superpowers and kit-build already cover your planning and review",
  "claude plugin marketplace add garrytan/gstack && claude plugin install gstack@gstack --scope user, then run /gstack:gstack-setup (needs Git, Bun 1.4.2+, and on Windows Git Bash and Node.js)",
  "https://github.com/garrytan/gstack", "1.106.5.0", "MIT",
  "free; telemetry off unless you opt in; the update check and outside reviews (code sent to Codex or Claude under your login) are on by default, each turns off with one setting",
  "Setup clones the 86 MiB repo, builds tools with Bun, downloads Playwright Chromium and registers 12 hooks in your settings.json. Its planning overlaps Superpowers: pick one lead per stage."),
 # ---------- avoid ----------
 ("Security", "TruffleHog (default use)", "avoid", "Secret scanner that checks found secrets against live services.", "—", "—", "—",
  "https://github.com/trufflesecurity/trufflehog", "—", "AGPL-3.0", "sends found secrets to providers", "gitleaks does the job offline."),
 ("Credits", "token-optimizer-mcp and similar proxies", "avoid", "Third-party proxies that rewrite tool output.", "—", "—", "—",
  "https://github.com/ooples/token-optimizer-mcp", "—", "MIT", "routes traffic through a third-party tool", "Small projects with bold claims; Headroom covers this if you want it."),
 ("Everything", "Mega-bundles (hundreds of skills at once)", "avoid", "Lists or plugins that install everything.", "—", "—", "—",
  "https://github.com/hesreallyhim/awesome-claude-code", "—", "varies", "large always-on context cost", "Lists are good for discovery; install from them selectively."),
]

ORDER = ["kit", "core", "saver", "realtime", "improve", "pack", "optional", "extra", "avoid"]
LABEL = {"kit": "In this repo", "core": "Core (profile lean = default install, full = opt-in)", "pack": "Packs (only for matching projects)",
         "optional": "Optional", "saver": "Token savers and routing (profile lean = default, full = opt-in)", "realtime": "Real-time info and research", "improve": "Self-improvement (free)", "extra": "Opt-in extras (read the note first)",
         "avoid": "Researched and not recommended"}

# Tracked by tools/check_updates.py. kind: release (latest GitHub release vs reviewed version) or commit.
UPSTREAM = {
 "Superpowers": ("obra/superpowers", "release", "7.0.2"),
 "Ponytail": ("DietrichGebert/ponytail", "release", "5.3.3"),
 "ECC (minimal hook mode)": ("affaan-m/ECC", "release", "2.2.3"),
 "Elephant/Goldfish commands": ("vshvedov/elephant-goldfish", "commit", "56e265c062f17288a818ed7efbf1f3ce6ee543fb"),
 "watermarks-remover: clean-user-facing-text": ("guillaumemeyer/watermarks-remover", "release", "0.7.0"),
 "gitleaks": ("gitleaks/gitleaks", "release", "8.30.1"),
 "OSV-Scanner": ("google/osv-scanner", "release", "2.7.1"),
 "Impeccable": ("pbakaus/impeccable", "commit", None),  # releases mix skill-v* and engine-v* tags
 "UI/UX Pro Max": ("nextlevelbuilder/ui-ux-pro-max-skill", "release", "2.15.0"),
 "Hallmark": ("Nutlope/hallmark", "commit", "04977e15f3dfd6ee4b74c887dac3eb52665d6c92"),  # no GitHub releases
 "Playwright MCP": ("microsoft/playwright-mcp", "release", "0.0.86"),
 "Graphify": ("Graphify-Labs/graphify", "release", "0.9.125"),
 "GitHub MCP server": ("github/github-mcp-server", "release", "2.3.0"),
 "Matt Pocock skills": ("mattpocock/skills", "commit", None),
 "I have ADHD (i-have-adhd)": ("ayghri/i-have-adhd", "commit", None),
 "RTK (Rust Token Killer)": ("rtk-ai/rtk", "release", "1.3.0"),
 "omnitrix": ("MdHashim1011/omnitrix", "release", "0.8.21"),
 "last30days": ("mvanhorn/last30days-skill", "release", "4.9.0"),
 "Agent Reach": ("Panniantong/Agent-Reach", "commit", None),
 "Improve System (BuildPartner)": ("austinmarchese/buildpartner-plugin", "commit", None),
 "Harness 2 (Google Research)": ("google-research/harness2", "commit", None),
 "Agent Skills (Addy Osmani)": ("addyosmani/agent-skills", "commit", None),
 "Taste skill": ("Leonxlnx/taste-skill", "commit", None),
 "claude-mem": ("thedotmack/claude-mem", "release", None),
 "Caveman": ("JuliusBrussee/caveman", "release", None),
 "Headroom": ("headroomlabs-ai/headroom", "release", None),
 "Obscura": ("h4ckf0r0day/obscura", "release", None),
 "GStack": ("garrytan/gstack", "release", "1.106.5.0"),
}

# Lean is the default install. Everything else in core/saver is "full" (opt-in, heavier).
LEAN = {"kit-handoff (context gauge)", "project-preflight", "kit-build", "kit-design", "kit-security", "kit-writing", "MdH Advanced Humanizer", "skill-ecosystem",
        "find-skills (skills CLI)", "Superpowers", "Karpathy guidelines", "Ponytail", "I have ADHD (i-have-adhd)",
        "watermarks-remover: clean-user-facing-text", "Context7", "gitleaks", "OSV-Scanner", "GitHub CLI (gh)",
        "RTK (Rust Token Killer)", "ccusage", "Built-in /compact and /clear", "Kit routing"}
# How much each item adds to every session (skills whose descriptions load at start). From the repos, 2026-12-02.
WEIGHT = {"ECC (minimal hook mode)": "very heavy: ~412 skills, 71 agents", "Matt Pocock skills": "heavy: 40 skills",
          "Agent Skills (Addy Osmani)": "heavy: 26 skills", "Impeccable": "heavy: 27 skills", "Cloudflare skills": "heavy: 24 skills",
          "Superpowers": "medium: 15 skills + session hook", "UI/UX Pro Max": "medium: 13 skills", "Gemini API skills": "light: 4 skills",
          "Supabase agent skills": "light: 2 skills", "Ponytail": "light: 6 skills + prompt hook", "Hallmark": "light: 1 skill",
          "MdH Advanced Humanizer": "light: 1 skill", "Caveman": "light: rules ~1,160 tokens", "I have ADHD (i-have-adhd)": "light: 1 skill",
          "Karpathy guidelines": "light: 1 skill", "watermarks-remover: clean-user-facing-text": "light: 2 skills + write hook",
          "RTK (Rust Token Killer)": "none: command hook, saves tokens", "ccusage": "none", "gitleaks": "none", "OSV-Scanner": "none",
          "GitHub CLI (gh)": "none", "Context7": "light: MCP tools", "omnitrix": "light: MCP tools", "Graphify": "light: 1 skill",
          "Elephant/Goldfish commands": "none until called", "find-skills (skills CLI)": "none",
          "GStack": "very heavy: 63 skills + 12 hooks"}

KEYS = ["category", "name", "tier", "what", "use_when", "skip_when", "install", "source", "reviewed", "license", "cost_privacy", "note"]


def main():
    data = [dict(zip(KEYS, i)) for i in ITEMS]
    for d in data:
        if d["name"] in UPSTREAM:
            repo, kind, pinned = UPSTREAM[d["name"]]
            d["upstream"] = {"repo": repo, "kind": kind, "pinned": pinned}
        d["pin"] = d["reviewed"]  # check_updates.py reads "pin"
        d["profile"] = "lean" if d["name"] in LEAN else ("full" if d["tier"] in ("core", "saver") else "ask")
        if d["tier"] == "kit":
            d["weight"] = WEIGHT.get(d["name"], "light: kit skill, loads by stage")
        else:
            d["weight"] = WEIGHT.get(d["name"], "light")
    (ROOT / "catalog.json").write_text(json.dumps({"verified": VERIFIED, "items": data}, indent=2), encoding="utf-8")
    md = ["# Catalog", "", f"Reviewed {VERIFIED}. Generated from `tools/build_catalog.py`; edit that file, not this one.", "",
          "START-HERE.md installs the Lean set by default and offers Full as an opt-in. Every item here is free to use. "
          "Every line says when to use an item and when to leave it off, because unused skills still cost context.", ""]
    for tier in ORDER:
        rows = [d for d in data if d["tier"] == tier]
        md += [f"## {LABEL[tier]}", ""]
        if tier == "avoid":
            md += ["| Name | Why not |", "|---|---|"]
            md += [f"| [{d['name']}]({d['source']}) | {d['note']} |" for d in rows]
        else:
            md += ["| Area | Name | Profile | Weight per session | What it does | Use when | Skip when | License | Cost / privacy | Note |", "|---|---|---|---|---|---|---|---|---|---|"]
            for d in rows:
                link = d["name"] if d["source"] == "this repo" else f"[{d['name']}]({d['source']})"
                md.append(f"| {d['category']} | {link} | {d['profile']} | {d['weight']} | {d['what']} | {d['use_when']} | {d['skip_when']} | {d['license']} | {d['cost_privacy']} | {d['note']} |")
        md.append("")
    md += ["## Install commands", "", "| Name | Last reviewed | Install |", "|---|---|---|"]
    md += [f"| {d['name']} | {d['reviewed']} | `{d['install']}` |" for d in data if d["tier"] != "avoid"]
    md += ["", "START-HERE.md installs the latest official release of each item and shows its version first. "
           "\"Last reviewed\" is the version the kit's author read; START-HERE flags anything newer (or reviewed as \"latest\") "
           "with what changed and installs it only on your yes. "
           "A weekly job (tools/check_updates.py) lists what changed upstream in UPDATES.md."]
    (ROOT / "CATALOG.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    print(len(data), "items")


if __name__ == "__main__":
    main()
