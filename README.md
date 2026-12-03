<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/banner-dark.svg">
  <img alt="Claude Starter Kit: a tool cabinet with six drawers, one for each stage of work (plan, build, design, secure, write, hand off). Only the design drawer is open, holding a card that reads kit-design, to show that only the lead for the current stage loads. Below it is an example of the line Claude ends each task with" src="assets/banner-light.svg" width="100%">
</picture>

[![Checks](https://github.com/MdHashim1011/claude-starter-kit/actions/workflows/checks.yml/badge.svg)](https://github.com/MdHashim1011/claude-starter-kit/actions/workflows/checks.yml)
[![Latest release](https://img.shields.io/github/v/release/MdHashim1011/claude-starter-kit)](https://github.com/MdHashim1011/claude-starter-kit/releases)
[![License: MIT](https://img.shields.io/github/license/MdHashim1011/claude-starter-kit)](LICENSE)
[![Paid items: none](https://img.shields.io/badge/paid%20items-none-2ea043)](CATALOG.md)

A small, free set of skills for Claude Code, installed with one prompt, plus a few rules that make Claude reach for the right skill at each stage of your work.

**Set it up:** open Claude Code and paste the prompt from [START-HERE.md](START-HERE.md). It shows what it plans to install and waits for your yes. To add only the plugin:

```
claude plugin marketplace add MdHashim1011/claude-starter-kit
claude plugin install starter-kit@claude-starter-kit --scope user
```

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/how-it-works-dark.svg">
  <img alt="How a task finds its skill: each stage, from a new project to long chats, with its icon, its lead skill and, where one exists, the fallback used when the lead isn't installed. The design stage is lit" src="assets/how-it-works-light.svg" width="100%">
</picture>

## Why I made it

New Claude Code skills appear on GitHub every day, and the hard part is knowing which ones to install and when to use them. Most people, me included, end up with dozens of them installed. The credits drain away and the results still miss.

I built this kit for my own work first, then shaped it so anyone can use it. It started with more than 45 skills, plugins and tools across 30 areas of work.

For each one I read the source and the license and checked its release history. I kept the useful, safe ones that are still maintained. What's left is a guide, one setup prompt, and a few skills of my own that make the rest work together.

## What you get

- A setup prompt that checks what you already have and shows the version it plans to install for each item before it touches anything. If a project has changed since I reviewed it, the prompt tells you what changed and installs it only if you agree.
- One lead skill for each stage of work: requirements, planning, coding, design, security and writing. Only the lead for the current stage loads, so a quick question stays cheap.
- Combined skills. `kit-design` takes what Impeccable, UI/UX Pro Max, Hallmark, Taste skill and Anthropic's frontend-design each do best and puts it in one workflow. `kit-build`, `kit-security` and `kit-writing` do the same for their own areas.
- Writing that sounds like you. READMEs, issues, commit messages, documents and posts go through the MdH Advanced Humanizer, and then a pass that strips hidden characters.
- Handoffs instead of compaction. When a chat gets long, Claude writes a short handoff file and your next chat picks up from there.

## Quick start

Paste the prompt from [START-HERE.md](START-HERE.md) into Claude Code. It asks what kind of work you do and adds only the packs that fit. Extras are offered one at a time. At the end you get a short report of what changed and how to undo it.

To install by hand, follow [INSTALL.md](INSTALL.md). [CATALOG.md](CATALOG.md) lists every item with its install command.

## What's in this repo

| Item | Runs when | What it does |
|---|---|---|
| `project-preflight` | you start something new | asks one round of questions, writes a short plan, then waits for your OK |
| `kit-build` | you write, fix or refactor code | sizes the task first and makes the smallest complete change; writes the test first for real logic; debugs from the root cause |
| `kit-design` | you build anything users see | reads your project and asks once, then plans a direction that avoids the usual AI look and builds to a strict quality floor |
| `kit-security` | code touches auth, input, files, payments or secrets, or you are about to deploy | scans secrets and dependencies, reviews by attack class, and reports only findings with real impact |
| `kit-writing` | you write READMEs, docs, GitHub text or posts | hands the writing to the MdH Advanced Humanizer and the clean-up to clean-user-facing-text |
| MdH Advanced Humanizer 2.22.0 | you write or edit anything | keeps every fact, number and citation, and your voice; formats citations; checks word limits and lost meaning |
| `kit-handoff` | every message, automatically | shows how full the chat is, keeps a small handoff file current, and moves you to a fresh chat before compaction loses anything |
| `/skill-ecosystem` | only when you type it | finds, audits, updates or removes skills safely |
| [KIT-RULES.md](KIT-RULES.md) | every session | the short rule block that decides which skill leads each stage |

## What gets installed

Everything is free. START-HERE asks which set you want.

- **Lean** is the default, and the one I recommend. It installs the kit, the MdH Advanced Humanizer, Superpowers, Karpathy guidelines, Ponytail, I have ADHD (for answer-first replies), watermarks-remover's clean-user-facing-text, Context7, gitleaks, OSV-Scanner, the GitHub CLI, RTK (which trims command output) and ccusage. It stays light, and no two items do the same job.
- **Full** is opt-in. It adds Matt Pocock skills, Agent Skills (Addy Osmani), ECC in minimal hook mode, Elephant/Goldfish, Graphify, Caveman and omnitrix. They help on big projects, but each one adds context to every session, and the catalog shows how much.
- **Packs** are offered only when your work needs them: design (Impeccable, UI/UX Pro Max, Hallmark, Taste skill, Apple HIG), backend and cloud (Supabase, Cloudflare), AI and data (Gemini, NVIDIA, mcp-builder), documents, browser testing, and real-time information (last30days, Agent Reach).
- **Extras** come one at a time, each with a note on its trade-offs: claude-mem, Headroom, Obscura and remove-ai-marks.

## How it keeps costs down

Two things drive the bill in Claude Code. Every installed skill adds a little to every session, and every message sends the whole chat again. The kit works on both.

- The default set is small, and the catalog shows what anything else would add per session.
- One skill leads each stage, so Claude doesn't load three that do the same job.
- Each kit skill keeps its detailed rules in separate files and opens them only at the step that needs them.
- Claude asks its questions once, up front. Clarifying costs far less than rebuilding a page or a feature.
- Long chats hand off before compaction. Each reply shows how full the context is, and the next chat starts from a handoff of about 2,000 tokens instead of the old conversation.
- Each task ends with a line such as `Skills: kit-build, Ponytail · skipped: kit-design (no UI)`, so you can see what ran. `npx ccusage@latest` shows where your credits went.

<img alt="The end of a real Claude Code reply with the kit installed. Claude added an empty-name check to a small Python function and a test file, then closed with: Skills: kit-build, ponytail, skipped: planning and review (task too small), Context n/a" src="assets/example-run.jpg" width="100%">

A real run from December 2026 on a small demo file. The reply ends with the skills that ran and the ones it skipped, with the reason.

I haven't measured these savings. They follow from how Claude Code bills context, and large benchmark runs would burn many credits for little extra certainty. Run ccusage before and after to see your own numbers.

## Good to know

- This is a guide and a starting kit, not a promise. Claude Code already handles small, clear tasks well. The kit helps most with planning, design quality, security checks and writing.
- The kit's rules sit in your `CLAUDE.md`, so Claude treats them as instructions. It follows them most of the time; when it doesn't, remind it or name the skill you want.
- The hooks run on your machine only. They make no network calls and write nothing. A handoff that came from somewhere else waits for your OK. [SECURITY.md](SECURITY.md) has the details.
- Third-party projects change. A weekly job compares each one with its latest release and opens an issue listing what changed. See [MAINTAINING.md](MAINTAINING.md) and [UPDATES.md](UPDATES.md).

## Questions

**Does it cost anything?**
No. The kit and everything it installs are free. You still need your own Claude Code access. The kit doesn't change what that costs; it only tries to make each chat use less of it.

**I already have skills installed. Will this clash with them?**
The setup prompt first checks what you have and skips anything that's already there. The rules name one lead skill per stage, so two skills that do the same job don't both load. If you prefer one of your own skills for a stage, edit that stage's row in the kit's block in `~/.claude/CLAUDE.md`.

**Does it work on macOS and Linux?**
Yes. Claude Code commands are the same on every system. On Windows the four command-line tools come from winget, and on macOS and Linux from Homebrew; [INSTALL.md](INSTALL.md) lists both. The context hook needs Python 3.8 or newer. Without it, the hook stays quiet and nothing breaks, but you lose the context meter and the handoff reminders.

**Does anything leave my machine?**
Not from the kit itself. Its hooks make no network calls and write nothing. The third-party items are separate projects. I read each one before listing it, but check its own repository before you install it. [SECURITY.md](SECURITY.md) has the details.

**How do I remove it?**
[INSTALL.md](INSTALL.md#uninstall) lists every uninstall command and the rules block to delete from `~/.claude/CLAUDE.md`. If setup made `.bak` copies of your files, you can restore those instead.

**Why isn't a skill I like in the kit?**
Usually because another item already does that job, because it costs money, or because it adds context to every session for little gain. If you think it deserves a place, [suggest it](https://github.com/MdHashim1011/claude-starter-kit/issues/new/choose).

## Credits

The kit's own skills are original text under the MIT license. The MdH Advanced Humanizer is my own work. Every other project is credited in [NOTICE.md](NOTICE.md) and linked rather than copied.
