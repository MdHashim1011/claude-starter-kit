# MdH Advanced Humanizer

A Claude skill that edits and writes text so it reads like a careful person wrote it for one reader. It is clear, specific and natural, and it keeps every fact, number, negation, citation and the writer's own voice.

## What it does
- **Humanize, polish, rewrite, proofread, shorten or expand** any text: emails, chats, posts, reports, lab reports, essays, cover letters and speeches.
- **Tone edits** on request: more confident, polite, warm, punchy, engaging or cautious. The facts stay the same.
- **Academic essays** built from your own task sheet:
  - an explicit question and thesis
  - focused body paragraphs with scoped, cited evidence
  - the strongest objection weighed
  - citations in APA, Harvard, IEEE, MLA, Chicago or ISO 690
- **Fidelity first:** it never invents facts, sources, quotations or personal stories. It never turns "after" into "because", or an offer into a promise.
- **Short answers:** the finished text plus only the notes you need. Ask for a "full report" to get a quality estimate.
- **Helpers (optional):**
  - exact word counts
  - citation and reference checks
  - DOI lookups
  - removal of hidden characters
  - an `overlap` check that finds any source wording copied without quotation marks
  - Word (.docx) output

## Install
See `INSTALL.md`. In short:
- **Claude app:** upload the zip in Settings → Capabilities → Skills.
- **Claude Code:** copy the folder to `~/.claude/skills/`.

## Try it
- "Humanize this: …"
- "Make this email firmer but polite: …"
- "Shorten to 120 words and keep every result: …"
- "Write a 300–350-word essay for this task sheet, ISO 690 numeric, research allowed: …" (attach the task sheet)

## How well it works (honest summary)
These are blind head-to-head tests on sealed texts that were never used for tuning. Claude Opus wrote every contestant, and ChatGPT judged each pair in both orders.

| Against | Everyday edits | Essays |
|---|---|---|
| Plain Claude (no skill) | 162–30 and 35–13 (two sets) | 58–6 |
| humanizer | 45–3 | – |
| stop-slop | 39–9 | – |
| kit-writing | 62–34 | – |
| a course-specific essay skill | – | 29–3 |
| Plain Claude, judged by five simulated readers (lecturer, manager, student, editor, general reader) | 120–40 (fresh set) | – |

**Bias checks:** every judge first had to catch planted errors (all five model families caught every one). Judges from four companies (OpenAI, Alibaba/DeepSeek, Google, Groq) re-judged the results, and none ranked a rival above this skill. Fidelity was also checked by code: no invented numbers, and no source wording copied without quotation marks.

**Limits:** these judges are AI models, and a human check is in progress. No tool can promise an AI-detector score, and this one does not try. It aims for writing that is genuinely good.

## Licence
MIT. See `LICENSE` and `THIRD_PARTY_NOTICES.md`.

## Install from the Claude Starter Kit

```
claude plugin marketplace add MdHashim1011/claude-starter-kit && claude plugin install mdh-advanced-humanizer@claude-starter-kit --scope user
```
