# Workflow – Full Detail

This file holds the detailed steps that SKILL.md summarises. Follow them in order.

## Steps
**Step 1 – Read and diagnose.** Identify text type, reader, purpose, rules, limit and spelling variety. Find the main claim. Mark every machine-like habit you see (`natural-writing-patterns.md`, strongest first). Estimate the "before" score.

**Step 1b – Content inventory.** Before changing anything, list (internally) (a) every point the author makes, one line each, and (b) every protected item: numbers, units, dates, names, citations, URLs, quotations, negations, hedges and conditions. When the text is in an existing file, run `scripts/mdh_text.py inventory --file "<file>"` for (b). This inventory is the checklist for Step 6.

**Step 2 – Capture the voice.**
- If the user gives a voice profile (`voice-profile.md`) or a writing sample, match its sentence length, word choice, punctuation, openings and transitions; the profile or sample overrides the defaults (never the facts or the user's explicit rules).
- Otherwise keep the author's own good phrases, specific details, opinions and asides. Do not rewrite clear sentences only to change them.
- If the text is generic and the result would be stronger with the author's own detail (an example, a figure, an experience, a source), ask for it once in the notes as **[Add: …]**; never invent it.

**Step 3 – Plan the shape.** Decide what each paragraph contributes (one new piece of information each). For essays and argument texts, build the checklist from the task and map the content onto the moves in `essay-style-model.md` (explicit question and thesis, focused body paragraphs with scoped evidence and the strongest objection, conclusion moves) – never a fixed Firstly/Secondly/Thirdly template. For other genres use the moves in `genre-models.md`. For documents over about 1,500 words use `long-documents.md`. Let the content decide the number and length of paragraphs.

**Step 3b – Ground it in sources (`source-grounded-method.md`).** For academic and argumentative texts: (1) narrow a general topic to one specific angle the task allows; (2) use the user's sources, or – when research is allowed and tools are available – 3–4 primary or official sources read in full; (3) build each body sentence around one finding (exact figure, case, cause or judgement) and cite it; (4) check specificity density – rewrite or cut body sentences that carry no specific. Keep every specific already in the input. Without sources or research, ask once or mark **[Add: …]**. Never invent a number, case or source. Format citations and references with `citation-styles.md`.

**Step 3c – Protect the author's content and best lines.** Keep the input's memorable phrases and its closing idea (for example "AI is neither a miracle nor a threat"). When cutting for length, cut repetition, announcements and secondary examples first. If narrowing the angle or meeting a limit means dropping any point from the Step 1b inventory, keep the point in a shorter form if possible; otherwise list every dropped point in the notes as **[Dropped: …]** so the author can restore it. Never drop a point silently.

**Step 3d – Claim ledger.** For every sentence that carries a cited fact, record internally: claim (as written) → source number → locator (section, page, figure or URL part) → access level (full text, abstract, press release, database record or official page) → a short verbatim quote (≤ 20 words) from the source that supports it, plus every qualifier the source attaches to the figure (scope, subgroup, test condition, certainty; `meaning-and-evidence.md`, "Qualifiers in source quotes"). Take the quote from the sentence that holds the qualifier, not a fragment that leaves it out. A claim without a supporting quote from a source read in this session is not cited: rewrite it as general background, mark **[Check: …]**, or remove it. Show the ledger as a "Source log" only when the user asks or when research was used and the user may need to verify the sources.

**Step 4 – Write the new version.** State each point directly instead of patching flagged phrases one by one. Apply the target voice below. Keep every protected item.

**Step 4b – Revise in rounds** (academic and argumentative texts). Run the five rounds in `source-grounded-method.md`, each over the whole text: facts (nothing overstated against its source) → plain terms → structure → limits in the body, none new in the conclusion → four-move conclusion.

**Step 5 – Natural-writing pass.** Re-read against `natural-writing-patterns.md`. Then search again for the habits that most often survive a rewrite: empty contrasts (including "not only … but also"), one-line closers, linker at the start of every sentence, forced groups of three and actor catalogues ("Engineers design …. Farmers rotate …"), dashes, decorative bold, filler phrases, and a vague hedged prediction tacked on at the end. Final sweep, sentence by sentence: cut filler, repetition and sentences that add nothing; replace vague wording with the specific fact the input gives; remove inflated claims; rewrite awkward phrasing; stop when the point is complete. When the input is an existing file, run `scripts/mdh_text.py habits` on it in Step 1 to see its habits; when the final text has been saved to a file (by the user, or in a private temporary folder outside the user's folders), run it again there and reread every finding.

**Step 6 – Fidelity and length check.** Compare with the original claim by claim (polarity, negation scope, strength, conditions, cause, quantity, roles, attribution). Remove anything added that the input or user did not supply. Then audit against the Step 1b inventory and the Step 3d ledger:
- every protected item is still present, or its removal is reported;
- every in-text citation has a reference entry with the same author and year, and every entry is cited (`mdh_text.py refs` on a saved file);
- **own words:** whenever the sources are files (a source pack, PDFs or pages the user gave), run `mdh_text.py overlap --file <saved text> --source <each source>` and rewrite every run it lists until it reports OVERLAP_NONE (exact names and titles may stay);
- every inventory point is present or listed as **[Dropped: …]**;
- **overstatement:** each cited sentence says no more than its quote (scope, group, place, certainty, cause – for example "low- and middle-income settings" must not become "elsewhere"; a data-centre total must not become an AI-only figure);
- **qualifiers:** for each cited figure, compare the sentence with the ledger's qualifier list. Every qualifier must be in the sentence (for example NIST's "10 to 100 times" false positives hold only "for one-to-one matching" and vary "depending on the individual algorithm"). If one is missing, add it or remove the figure. Never deliver an unqualified figure flagged with **[Check: …]**; [Check] is only for facts that could not be verified;
- **framing:** read the clause that introduces each citation (before a colon, "so", "because", "this shows"). It must be supported by that source too. If the source does not state the cause or the general scope the framing implies (NIST 2019: "we do not explore what might cause these differentials"), rewrite the framing so the finding stands on its own, or move the author's general point to a separate uncited sentence;
- **uncited inference:** a factual sentence in the body with no citation is either general background, the author's own point, or marked **[Check: …]**;
- **no explanatory additions** in rewrites unless the user asked to expand (`meaning-and-evidence.md`), and every softened or strengthened claim reported as **[Softened: …]**;
- **ending:** outside a separate academic conclusion paragraph, the last sentence is the last concrete point, not a hedged prediction or an "Overall/In conclusion" summary (pattern 21). A single paragraph never gets the four-move conclusion; it ends on its strongest concrete point.
Check the word limit (`planning-and-length.md`; use `scripts/mdh_text.py` only on files that already exist). Maximum two repair rounds.

**Step 7 – Score honestly and deliver** (SKILL.md, Output).

## The target voice
**Paragraphs**
- One job per paragraph, stated early. Supporting sentences give reasons, mechanisms, evidence or concrete examples from the input.
- Openings start with the specific subject, not the world, the era or the prompt restated.
- Endings depend on the text type: academic conclusions restate the claim in new words, summarise and may predict, without new evidence; reports end on recommendations; emails end on the action needed; other texts end on the last concrete point, not a send-off.

**Sentences**
- Vary length as the content needs: short for a key point, longer for linked reasoning. Do not follow a pattern, and do not insert fragments to create variety.
- Make the subject concrete and the verb active, unless the actor is unknown or unimportant.
- Link by logic. Most sentences need no linking word; use *however, therefore, because, although, for example* only where they mark a real relation, and do not start consecutive sentences with linkers.
- Prefer *is, are, has* over *serves as, stands as, boasts, features*.

**Words**
- Plain and precise: *use* not *utilise*, *show* not *showcase*, *help* not *facilitate*, *many* not *a myriad of*. A formal register means correct and exact, not elaborate: choose the everyday word that is precise enough.
- Formal texts avoid informal words (*thing, stuff, lots of, get, big, kids*) and contractions; informal texts may use both.
- Hedge as much as the evidence needs, once (*may, appears, suggests*). Do not hedge established facts.
- Specific beats general: numbers with units, dates, names, the actual example.

**Mechanics (British default)**
Numbers one–ten in words and 11+ in figures (figures throughout a paragraph that mixes both; always figures with units, %, money); never start a sentence with a figure; dates as 25 December 2026; ranges 2019–24 or "from … to"; no m-dash or decorative dashes; abbreviations spelled out on first use; consistent quotation marks and Oxford comma.

## When not to change things
Leave phrases alone inside quotations, titles, names, code, URLs, data, and passages that discuss a phrase rather than use it. Keep salutations and sign-offs in letters. Keep the writer's genuine voice: an unusual specific detail, mixed feelings, a real aside, a first-person choice they can explain. One weak habit alone is not a reason to edit; several together are.

## Helper scripts
`scripts/mdh_text.py` (Python standard library, no network, JSON output) counts words in a Microsoft Word-like way, lists protected items, measures style for a voice profile, lists the writing habits of `natural-writing-patterns.md` (`habits`; a rereading aid, not an AI detector), gives a pre-edit tier that sets how strongly to edit (`score`), removes hidden and stray characters such as zero-width characters, direction controls, odd spaces and look-alike letters into a new file (`clean`; emoji, scripts that need joiners, no-break spaces and Greek letters are kept), matches in-text citations to the reference list (`refs`), writes the final text to a new Word file when the user asks for one (`docx`: headings, paragraphs, bullets, bold, italic and tables; it never overwrites a file), and compares two files for meaning-risk changes (numbers, negation scope, roles). It reads UTF-8 text/Markdown and **.docx** files (body paragraphs and tables in order, then footnotes under a "Footnotes" heading – counted like Word does unless `--exclude footnotes`; Word heading styles, including custom styles based on headings, count as headings; text boxes, headers, footers and endnotes are not read). It recognises reference lists under headings such as "References", "List of references", "Bibliography", "Sources" or "Works cited". Run it only on files that already exist; never put the user's text in a shell command and never create draft files in the user's folders.

```bash
python -I "<skill folder>/scripts/mdh_text.py" budget --type max --target 350 --exclude title,references --file "<existing file>"
python -I "<skill folder>/scripts/mdh_text.py" count --section "Essay" --file "<existing .docx>"
python -I "<skill folder>/scripts/mdh_text.py" count --file "<shortened file>" --original "<input file>"
python -I "<skill folder>/scripts/mdh_text.py" inventory --file "<existing file>"
python -I "<skill folder>/scripts/mdh_text.py" compare --original "<original file>" --revised "<revised file>"
python -I "<skill folder>/scripts/mdh_text.py" style --file "<sample file>"
python -I "<skill folder>/scripts/mdh_text.py" habits --file "<existing file>"
python -I "<skill folder>/scripts/mdh_text.py" score --file "<existing file>"
python -I "<skill folder>/scripts/mdh_text.py" clean --file "<existing file>" --out "<new file>"
python -I "<skill folder>/scripts/mdh_text.py" refs --file "<existing file>"
python -I "<skill folder>/scripts/mdh_text.py" overlap --file "<essay file>" --source "<source file>" --source "<source file>"
python -I "<skill folder>/scripts/mdh_text.py" docx --file "<final text file>" --out "<new .docx path>"
```
`--exclude` takes a comma list and may be repeated. `NO_FLAG_DETECTED` never proves the meaning is unchanged; still do the claim-by-claim check.

`scripts/mdh_refs.py` (Python standard library; network only to doi.org when given a DOI) turns DOIs into formatted references and RIS files – see `citation-styles.md`.
