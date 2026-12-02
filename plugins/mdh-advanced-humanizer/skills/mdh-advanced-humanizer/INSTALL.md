# Install and use – MdH Advanced Humanizer

## Claude app (claude.ai, desktop) – upload the skill
1. Download `mdh-advanced-humanizer-v<version>.zip` (the zip contains the folder `mdh-advanced-humanizer/` with `SKILL.md` at its top level).
2. In Claude, open **Settings → Capabilities → Skills** (code execution must be enabled) and upload the zip.
3. Start a chat and ask, for example: "Humanize this text in British English, max 250 words:" followed by the text, or attach a .docx/.txt file.
4. Scripts (`scripts/`) run only where Claude has code execution; without it the skill still works and labels word counts as estimates. DOI lookups need internet access.

## Claude Code
- Personal (all projects): copy the folder to `~/.claude/skills/mdh-advanced-humanizer/` (Windows: `C:\Users\<you>\.claude\skills\mdh-advanced-humanizer\`).
- One project: copy it to `<project>/.claude/skills/mdh-advanced-humanizer/`.
- Invoke with `/mdh-advanced-humanizer <request>` or simply describe the writing task.

## Requirements
- Python 3.8+ for the helper scripts (standard library only, nothing to install).
- `mdh_text.py` never uses the network. `mdh_refs.py` contacts only doi.org, and only when given a DOI.

## Good requests
- "Proofread only – return only the corrected text: …"
- "Rewrite this as an academic essay, APA 7, max 300 words, research allowed: …"
- "Shorten to 150 words and keep every result: …"
- "Build my voice profile from these two samples" (attach files), then later "Use my voice profile: …".
- "Turn these DOIs into Harvard references and an RIS file: 10.xxxx/…".
- "Check that every citation in my essay has a reference entry" (attach the file).
- "…and give me the final essay as a Word file" (needs code execution; the file is new and never overwrites yours).
- "Make this a short WhatsApp message to my friend: …"; answers come back as the text plus only the notes you need – ask for a "full report" to see a quality estimate.

## What it is
A writing-quality skill: clear, specific, accurate text that keeps every fact, citation and your voice. Its checks look for weak writing habits and fidelity errors, not for AI-detector scores.

## What the skill will not do
Promise or target AI-detector or similarity scores, hide AI use where an institution requires disclosure, invent facts or sources, or remove citations and declarations.
