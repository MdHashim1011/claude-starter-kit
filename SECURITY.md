# Security

## What the kit runs on your machine

- The hooks in `plugins/starter-kit/hooks/hooks.json` run `scripts/kit_context.py` on every message, at session start and before compaction. The script uses only the Python standard library, makes no network calls, and reads two things: the current chat's transcript file (to measure context) and `.claude/handoff/HANDOFF.md` in your project. It writes nothing.
- A handoff that was not written on your machine, such as one committed into a repository you cloned, is shown to you as untrusted notes. Claude acts on it only after you confirm.
- Handoff files stay private. The `kit-handoff` skill puts a `.gitignore` in `.claude/handoff/`, so they are not committed or pushed.
- The kit's skills are plain instructions. The only code among them is the hygiene scanner in `kit-writing/scripts/` (standard library, no network).

## Third-party items

The catalog links to other projects; nothing from them is copied here. Each was read before listing (hooks, scripts, install steps, network calls, license), and a weekly job flags upstream changes that touch hooks or scripts. Review an item's own repository before installing it.

## Reporting a problem

Open a GitHub issue for anything that is not sensitive. For a vulnerability, use the repository's **Security** tab and choose **Report a vulnerability**, so the details stay private until a fix is out.
