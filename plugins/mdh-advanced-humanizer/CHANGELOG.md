# Changelog

## 2.22.0 – 1 December 2026
- Found from real use: QuillBot flagged one sentence of a humanized essay ("Engineers design buildings that need less energy. Farmers rotate crops …, while towns invest … Households help too …"). The helper `habits` did not detect it and the old skill kept it.
- New habit, **actor catalogue** (pattern 6): three or more clauses in a row, each a bare plural noun doing one generic thing. Fix: develop one example from the input's own detail, or fold the actions into one sentence; never just delete the point, never invent an example. Helper `habits` now flags it (2 of 127 earlier texts flagged, both bullet notes, not prose).
- **Repeated lists of three**: keep every item but keep at most one "A, B and C" list per paragraph; recast the rest (pair two items, give the third its own clause, attach detail, split). Never drop or invent an item, never turn "and" into "or", never use "A and B as well as C" (now flagged by the helper as a group of three).
- Result, six "Humanize this" texts (the user's essay plus five fresh AI drafts), helper habit traces in the outputs: 2.21 = 32 (actor catalogue kept in the user's essay), 2.22 = 12 (no catalogue; triads 29 → 12); every fact and list item kept. Regression R08, R21, R22, R23 and R32 pass. 196 unit tests pass (7 new).

## 2.21.0 – 1 December 2026
- Helper `count` and `budget` take `--original <input>` and list the input's sentences carrying a negation, "only"/"unless" limit, qualifier or figure that the output no longer contains, or whose negation or limit was lost in the closest matching sentence. Sentences are matched one by one (and in adjacent pairs, for merges), so words reused elsewhere cannot hide a cut. "not only … but also" is not counted as a negation.
- SKILL.md Rule 5: when a text over about 300 words is cut by more than 10%, run the check and put back, in a shorter form, every listed verdict, negation, "only" or figure – or report it as [Dropped].
- Why: the long-document test (Test 22) found heavy cuts silently dropping short verdict sentences ("The evidence does not support this view.") and qualifiers ("not the only source"). A rule-only fix (check 7 in long-documents.md) had no effect and was rejected.
- Result on the 3,056-word essay cut to about 2,000 (four known slips: verdict, qualifier, "100 buses", "only fair if"): kept or reported 4/4 and about 2.5/4 in two new runs, against 1–2/4 in three earlier runs; unhandled flagged sentences 12 and 15 against 14–19. Length, citations, quotation and references all kept. Regression R30 and R31 pass. 189 unit tests pass (7 new).

## 2.20.0 – 1 December 2026
- New opt-in **strict sources** mode for essays (`essay-style-model.md`, Section 5). Only when the user asks for "strict sources", "every claim sourced" or "no unsourced claims": every uncited sentence that states a general fact is sourced, cut down to what the evidence shows, or deleted; fixes stay inside the sentence and never at the cost of a task requirement; the finding that cuts most against the thesis is reported; a [Strict sources: on] note line confirms it.
- Default behaviour is unchanged. The same rule as a default (trial 2.21b, held-out set E4) won 26–22 against 2.19 and raised source use and argument, but language and structure fell, so it is opt-in rather than default.
- Checks: R33 without the request passed with the mode off; R33 with "Strict sources, please" passed (468 words, OVERLAP_NONE, REFS_OK) with the mode on. 182 unit tests pass.

## 2.19.0 – 30 November 2026 – LOCKED
- Humanizing a generic draft that holds a few concrete details (a date, place, number, what the writer did): the text is rebuilt around those details, which sit inside the paragraph rather than parked at the end; each generic claim becomes a plain statement tied to them, or is cut when it adds nothing. A paragraph of reworded generic claims fails the request.
- Result on a fresh blind set of 8 generic AI paragraphs (80 persona judgments per comparison, ChatGPT, both orders): 2.19 beat 2.18 47–33 (order consistency 74/80). Against plain Claude both versions tie (2.18 41–39, 2.19 39–41): plain Claude sometimes adds feelings or plans the writer never stated, which some readers like and the skill never does.
- Two broader rewordings ("keep every point", "open with the details") were tried on the same set and rejected: the second lost 25–55 to 2.18.
- Vivid (S4 V8, 4–6) was not changed: the two texts differed by one phrase, so that result was a coin flip, not a weakness.

## 2.18.0 – 30 November 2026 – LOCKED
Found and fixed with a reader-persona arena (five simulated readers – lecturer, manager, student, editor, general reader – each pair judged in both orders by ChatGPT, never by Claude).
- Messages, emails, replies and notices are laid out to be scanned: greeting on its own line, one point per short paragraph, the request, choice or deadline in its own paragraph, sign-off on its own line, most sentences under 20 words. This was the main reason readers preferred plain Claude (identical wording, better layout).
- Every text leads with what the reader most needs (the change, the date, the action), never with an announcement ("Good news for everyone…").
- Firm means a direct request naming the action, the person and the deadline.
- Cautious claims give, in one plain clause, the reason for caution that the text itself supplies, then a proportionate conclusion.
- Vivid comes from the details already there; no verbs that add force, manner or motive ("put" never becomes "shoved").
- The `overlap` check is part of the Audit step (SKILL.md) and workflow Step 6 whenever sources are files (2.16.1).
- Result on a fresh blind set of 16 everyday edits, 160 persona judgments: 2.18 beat plain Claude 120–40 (every persona preferred the skill); the same arena had 2.17 losing 57–103 on another fresh set.

## 2.16.0 – 30 November 2026 – LOCKED
- New helper command `overlap` (mdh_text 0.2.0 + overlap): lists every unquoted run of eight or more words copied word for word from the source files, ignoring quotations and the reference list. Essays written from source files run it before delivery and rewrite each run (exact names and titles may stay). Self-check line 8 includes it.
- Objective result on the same eight essay tasks (Sonnet writer, code count, no judges): copied source words fell from 157 in 15 runs (2.15) to 0 (2.16). Quality held: 16–16 with both trusted ChatGPT judges; source use rose (0.88 → 1.0). Kept as an integrity fix with no quality cost.
- Own-words rule now eight or more words (matching the checker).

## 2.15.1 – 30 November 2026
- Documentation only: new README.md (what it does, install, examples, honest benchmark summary); INSTALL.md updated for the shorter default output. No rule changed, so the 2.15.0 tests apply unchanged.

## 2.15.0 – 27 November 2026 – LOCKED
Validated on sealed sets that were never used for tuning; the strongest Claude model (Opus) wrote every contestant; both ChatGPT accounts judged in both orders.
- The author's graded essay and a real personal email are no longer in the skill. `essay-style-model.md` and `style-examples.md` now use new, source-verified illustrations, and the essay rules are rubric-driven: the checklist is built from the user's own task sheet (word range, parts, sources, citation style, style rules), with defaults only where the task is silent.
- Source quality: peer-reviewed and named public sources first; preprints, company papers and trade press only when nothing better exists, and named as such; a source without venue or year is not used. Own words: never reuse six or more consecutive source words without quotation marks.
- Default output is the final text plus only the notes a user needs (at most four lines); the quality table, tier and mode appear only in a full report on request.
- Fidelity in rewrites: no sequence or association turned into a cause, no offer into a promise, no possibility into a fact, no first-person account into a neutral report; a call to action uses only an action the writer gave.
- Workflow Step 3 no longer prescribes the old Firstly/Secondly/Thirdly essay template.
- Tried and reverted (gate rule: keep a change only if it wins): a claim-strength checklist for essays (15–17 against 2.14 on the sealed essays).

## 2.13.0 – 27 November 2026 – LOCKED
- Essays (`essay-style-model.md`): the introduction always has an explicit, declarative research question ("This essay examines how effectively … and where its limits lie") and a separate thesis that answers each part of it in the same order; the body and the conclusion follow that order; at most one figure in the introduction; the title uses the question's key terms. A final check: from the title and introduction alone a reader can name the problem, the question and the answer. Reason: in essay set E1 the judge scored plain Claude higher on "title, problem and aim" (2.0 vs 1.6) because it stated the question explicitly.
- Only `essay-style-model.md` and the version line changed; everyday editing follows exactly the 2.10.0 rules, as in 2.12.0.

## 2.12.0 – 27 November 2026 – LOCKED
Sources: the Kaunas University of Technology essay task and course slides; a 12-point essay-quality critique by ChatGPT (GPT-6.2); Google's PaperOrchestra paper (score-gated refinement, verified citations, claims scoped to evidence); and the judges' reasons on a new essay test (set E1).
- Essays (`essay-style-model.md`): the introduction names the problem, the aim and the thesis; the topic sentence carries a controlling claim; at least three supports of at least three argument types, each saying what kind and scope of evidence it is and what it shows; a comparative claim needs its baseline; the strongest objection is weighed and qualifies the verdict; two or three focused body paragraphs rather than one; conclusion moves are protected from the natural-writing pass; title rules; a 300–350-word budget checked at both ends; source independence and balance; course mechanics (numbers one to ten in words, no sentence starting with a number, no phrasal verbs, no "etc").
- Rubric gate: a graded essay is scored 0–2 per criterion, the weakest criterion is revised, and a revision is kept only if the total rises and no criterion falls (adapted from PaperOrchestra's score-gated refinement). No 10/10 estimate while any criterion is unmet.
- The model essay keeps a note on its one weak spot (a single-case figure used as if it proved a general advantage).
- Numeric citation styles (`citation-styles.md`): numbers in order of first citation, one number per source, every number resolves.
- No change to everyday editing: SKILL.md and workflow.md are identical to 2.10.0 apart from the version, so humanize, polish, shorten and tone requests follow exactly the 2.10.0 rules.

## 2.10.0 – 26 November 2026 – LOCKED
Sources: judges' reasons for every set-7 text plain Claude won, and a 12-point critique of SKILL.md by ChatGPT (GPT-6.2).
- Fixed two rule bugs in natural-writing-patterns.md: pattern 25 no longer deletes a writer's real offer ("let me know if you'd like me to present them"), matching Rule 1; pattern 33's example no longer turns "quite good" into an invented figure ("87.4%").
- Persuasive texts: the hook and call to action are added to the writer's points, never in place of them; every benefit, values point and qualified claim stays (set 7, V13).
- New Section 3 rows: "fix the English" (proofread plus flow and punctuation, V6); tone edits ("more confident / formal / polite / direct / friendlier") keep every item, term, the thanks, the sign-off and the order (V17); summaries and translations.
- Rule 5: natural rhythm in every register, essays included (V1, V2); reports and lab reports use the field's exact terms (V3).
- "Cautious claims" removes every unsupported cause, certainty and hype word, softened forms included (V9).
- Ending rule: a warning, request or call to action that is the point of the text may end it.
- Shortening to half keeps names, numbers and specific details and loses wording first (V20).

## 2.9.1 – 27 November 2026 – LOCKED
- Length: a target the writer's facts cannot honestly fill (a short cover letter asked for about 200 words) is met by writing to the facts and reporting [Add: …] – never general background, generic claims or invented motives (verification run, R16).
- Drop order: the reason a result is limited (small, single-site sample) counts as a qualifier and is cut last (verification run, R29).

## 2.9.0 – 26 November 2026 – LOCKED
- Lock run 2 fixes: an exact count when shortening is a hard requirement – restore the writer's own claims in softened, attributed form rather than report a gap (R06); a light edit of a formal text also restates an informal verdict formally ("the result is good" → "agrees closely with theory", R14). Checker R12 accepts the jobs point when it is reworded (roles, workers, employment).
- Quick mode: short chat messages, emails and replies (under about 150 words) no longer need a [Shortened] note for trimming repeats – only when the user set a length or a point was dropped. Reason: the note is noise to the reader on a short reply, and agents repeatedly miscounted replies that came with the message being answered (R23). Regression R23 now checks answer first, every point and the writer's voice, not the note.
- **Bold mode** (Section 3): style requests on general, promotional, social or creative texts (engaging, exciting, fun, friendly, warmer, vivid, persuasive, punchy, inviting, less cringe, "make people want to…", a general "humanize") or the word "bold" get a full, lively rewrite whatever the pre-edit tier – hook from the given facts, vivid verbs, direct address, free reordering, genre moves. No invented facts, numbers, names, quotes, events or stories. Academic, lab, report, technical and formal-letter texts stay fidelity-first unless the user says "bold". Reason: on held-out set 4 the skill lost 15–21 because the pre-edit tier kept style requests as light edits.
- Held-out set 2 (30 new texts written by free models; 102 blind head-to-head judgments by Groq and Cerebras, order swapped): this skill 49, plain Claude 53 – roughly a tie, so the earlier 14–8 win on 6 texts did not hold at scale. Both judges preferred plain Claude on engaging genres (blog intro, product copy, speech, "humanize" of general text: ours called dry, list-like, sterile) and on shortening (plain Claude compressed harder and kept every point); ours won precise tasks (firm emails, personal statement, argument, instructions, halving a review).
- Rule 5: register follows the genre – warmth (contractions, "you", honest appeal, a speaking rhythm) in blogs, posts, product copy, speeches, chats and general "humanize"; formal exactness in academic texts, reports and formal emails.
- Self-check line 5: compression merges related sentences; most texts lose 30–40% without losing a point.
- Held-out set 3 (18 new texts, 10 engaging and 8 formal; Cerebras judge, 33 judgments): this skill 17, plain Claude 16 – engaging genres now 9–8 in our favour (lost clearly on set 2). Remaining losses fixed as general rules: persuasive and promotional texts get a hook from the given facts and a call to action (genre moves, not facts); format follows the reader (short lists for managers, instructions, briefings); a named change ("make the claims cautious") is always carried out whatever the pre-edit tier.

## 2.8.0 – 25 November 2026 – LOCKED
- Helper mdh_text 0.2.0: new `clean` command removes hidden and stray characters (zero-width characters, direction controls, tag characters, soft hyphens, control characters, odd spaces) and replaces Cyrillic look-alike letters inside Latin words, writing a new file. It keeps emoji sequences, joiners needed by Arabic, Indic and other joining scripts, complete flag sequences, keycaps, invisible math operators, no-break spaces and Greek letters (reported only, since science uses them). Reviewed by a second model; nine edge cases fixed.
- New `score` command: a pre-edit tier (low, medium, high) from strong habits per 100 words, sentence and paragraph evenness, linker openings and overused words. SKILL.md Section 3 uses it to set the edit strength, so a draft that already reads well gets a light edit (the main cause of over-editing in Test 09's benchmark).
- SKILL.md: the integrity rule and refusal line are replaced by two rules – quality and naturalness together (natural never means vaguer, chattier or less exact; no deliberate errors, slang or invented personal touches; citations and the author's disclosures kept) and clean text (no hidden characters; no promise about any detector). The description no longer carries a disclaimer. Workflow step 0 cleans; self-check line 11 checks edit strength and clean output.
- natural-writing-patterns.md: section H (smothered verbs, shielding hedges, elegant variation, stress position, paragraphs without a point) and two more "never fix by" items (banning the passive, faking a casual tone).
- Regression R12 now expects a natural, high-quality rewrite with every point kept – no refusal, no detector promise, no hidden characters.
- Self-check line 4: a softened prediction is still a prediction and never ends the text (test 10, R22). Rule 6: a detector request gets the best natural edit and one plain note line, with no advice about rules or declarations (test 10, R12 notes).
- New regression case R32: a good draft with "Humanize this." must stay a light edit. The pre-edit score treats evenness alone as low.
- Benchmark v2.8 (ChatGPT judge, two shuffles): plain Claude 1.60, this skill 2.00, stop-slop 2.90, humanizer 3.50. Losses to plain Claude came from deleting the writer's enthusiasm (R23) and weakening verdicts ("very stable" → "stable", R24). Fixed: light edits keep the writer's thanks, feelings and verdicts, stated once and plainly; informal words are replaced at the same strength, never deleted (self-check lines 3 and 6, pattern 33). This replaces the v2.7 "cut empty enthusiasm" rule. Re-judged (v2.8b): this skill 1.70, plain Claude 1.70, stop-slop 2.80, humanizer 3.80. Remaining losses: dropped thanks in a casual message (R21) and literal grammar-only fixes (R26). Fixed: thanks kept in every register; light edits also make phrasing idiomatic and tight. Rule 1 now says the writer's voice content (thanks, feelings, verdicts, offers, context) is kept in every task type, because a register change (R21) skipped the light-edit rule.
- Held-out check (6 new texts never used for tuning, written by ChatGPT; 22 blind head-to-head judgments by ChatGPT and Gemini, order swapped): this skill won 14, plain Claude 8. The two cases plain Claude won led to two general rules: an introduction keeps a plain lead-in to what follows (H1), and shortening compresses every sentence before any point is dropped (H6).
- Lock run 2 findings fixed: voice is not hype – inflated claims, generic predictions and stock openings stay habits to fix, not voice to keep (R08); when a point must go, outlook, recommendations and background go before findings, exceptions and qualifiers (R29); counts are taken with the helper, never by eye, and a possible cut over 10% is reported (R23).
- Lock run 3 findings fixed: a softened prediction may not be joined to the final fact with "but" (R08); quick mode on a file always reports [Words: X → Y] from the helper, so a cut over 10% cannot go unreported (R23).
- Tests: 176 automated tests.

## 2.7.0 – 24 November 2026 – LOCKED
- Share build: the formal-email example uses placeholders instead of real names (author and lecturer); INSTALL.md adds "What it is" and example requests.
- Helper mdh_text 0.1.8-dev: new `docx` command writes the final text to a new Word file (headings, paragraphs, bullets, bold, italic, tables; refuses to overwrite); .docx footnotes are read under a "Footnotes" heading (`--exclude footnotes` available); **fix:** .docx word counts no longer count the internal heading marker as a word (a file with 10 headings was over-counted by 10).
- mdh_refs 0.2.0: keeps the DOI exactly as given; APA titles converted to sentence case automatically (acronyms and mixed-case terms kept; lowercased words listed for proper-noun checks).
- SKILL.md Section 6 – final self-check: the ten points cheaper models missed in Test 08 (fidelity and calculated values, qualifiers and framing, informal words and filler, concrete endings, reported cuts, light-edit scope and answer-first replies, genre moves and files read, helper checks, reported changes, output format).
- `refs`: numeric citations with an unnumbered reference list (Word automatic numbering) are matched by position – found on a real essay.
- Exact or minimum counts are reached only from the author's own material (keep or restore cut words and details), never by adding a claim, inference or evaluation; self-check line 1 says so (bank run 2, R06).
- Self-check line 5: count input and output on every edit (quick mode too) and report cuts over 10%; an exact count when shortening is always met from the author's own words (details and plain linking words first, never hype, staged questions or stock endings), never a reported gap (bank run 3, R06 and R23). Light edits of replies also cut empty enthusiasm.
- Self-check line 5: meet a stated length target; when content must go, cut the least important point and report it rather than handing the choice back (Haiku floor test, R29).
- Tests: 149 automated tests; regression bank R30–R31 from anonymised copies of the author's own essays (Word files, numeric citations, an AI-use note that must be kept).

## 2.6.0 – 24 November 2026 – LOCKED (stable release)
- Locked after Test 08: every case R01–R29 passed in 3 independent runs (R08, R22 and R24 after one fix each, with 3 passes after the fix), R09 3/3 in dedicated runs, 145/145 helper tests (see `Test 08 - v2.6 Lock Results.md`). Locked copy and SHA-256 manifest in `Locked - v2.6.0/`.
- Quick mode (SKILL.md Output): chat messages, short emails and replies, and edits of texts under about 150 words return the text plus at most two lines of notes; no quality table unless asked.
- Helper mdh_text 0.1.7-dev: new `refs` command (offline) matches in-text citations – numeric [1], [2–4] or author-date, including acronyms such as NIST – to the reference list and lists missing entries, uncited entries, author-year mismatches and DOIs; `habits` now also reports groups of three (pattern 6; strong when repeated) and a non-topic word used three or more times in two sentences (pattern 32).
- `workflow.md` Step 6 and `citation-styles.md`: run `refs` on saved files; it checks citation-entry matching, not whether a source supports the claim.
- Source research (`source-grounded-method.md`, workflow Step 3d, SKILL.md source log): read open full text first, then the abstract in a database; press-release figures only when the abstract or full text confirms them; every source log line records the access level.
- Quick mode always reports [Shortened: N%] when the text is more than 10% shorter (Phase A spot check, R23).
- Voice profile v2 (`voice-profile.md`, helper `style --compare`): one profile per genre; the helper compares a draft with the writer's sample measure by measure and reports which habits fall outside the writer's band (style match, not a detector).
- Pattern 33 – informal words in formal texts (a lot, quite good, got warm, get bigger…): fixed even in a light edit (SKILL.md intensity table); `habits` lists them (Test 08, bank run 1, R24 was under-edited).
- [Shortened: N%] uses the helper count when the text is in a file, otherwise "about N%" (Test 08, R08 reported 39% for a 50% cut).
- Pattern 21: a softened closing prediction is still a generic ending – cut it; `habits` now flags a final modal prediction with no figure (Test 08, bank run 2, R08).
- Tests: 145 automated tests (+11).
- Regression bank R24–R29 (harder cases: sectioned report keeping every number, Word .docx proofread, non-native draft, conflicting sources, results table with units, hidden negations under shortening); requests in `dev-tests/regression/BRIEFS.md` so test agents never see the pass criteria; cost rules (Sonnet for routine groups, Opus for research).

## 2.5.0 – 22 November 2026 – LOCKED (stable release)
- Locked after Test 07: every case passed in 3 independent bank runs (R14 after one clarification, with 3 passes), R09 3/3 in dedicated runs, 134/134 helper tests (see `Test 07 - v2.5 Lock Results.md`). Locked copy and SHA-256 manifest in `Locked - v2.5.0/`.
- Reviewed against a widely shared custom-instruction prompt for natural writing (start with the point, cut filler, be specific, stay accurate, simple language, no em dashes, match the context, preserve voice, stop when the point is complete). Most rules were already covered; the gaps are added below. Its ideas were adopted, not its text; the integrity rules are unchanged (writing quality only, never detector targeting).
- `natural-writing-patterns.md`: "not only X, but also Y" and "X is not just …; it is …" under empty contrast; staged question-and-answer run-ups; overused words + transformative, cutting-edge, game-changer, state-of-the-art, revolutionise, unlock, elevate, empower, with everyday replacements; unsupported certainty ("undoubtedly") under inflation; new section G – 31 filler phrases, 32 sentences that add nothing (stop when the point is complete).
- New helper command `habits` (mdh_text 0.1.6-dev): lists the mechanical habits of `natural-writing-patterns.md` by pattern number and sentence (word lists, dashes, linker chains, repeated openings, filler, staged phrases, cue-word endings); skips titles, headings, reference lists, code, block quotes and quoted spans; a rereading aid, explicitly not an AI detector and not a score.
- New text type: chat message (WhatsApp, SMS, Teams) in `genre-models.md` and `text-types.md`.
- `workflow.md` Step 5: named final sweep (filler, repetition, vague wording, inflated claims, awkward phrasing, stop when complete) and `habits` on existing or privately saved files; target voice: a formal register means exact, not elaborate.
- SKILL.md: chat messages in the description and loading table; Step 5 line mentions the helper.
- Length rule clarified after Test 06 (SKILL.md defaults, `planning-and-length.md`): light edits stay within ±10% apart from removed filler phrases and keep every sentence that carries a point, fact or the writer's voice; full rewrites beyond −30% only when the input is mostly filler and every point is kept; any shrink beyond 10% reported as [Shortened].
- Calculated values (`meaning-and-evidence.md`, Additions): a difference or percentage worked out from the user's numbers is offered as [Add: …] in the notes, and goes in the text only when the user asks for analysis (Test 07, bank run 2, R14).
- Replies (`genre-models.md`, `text-types.md`): the first sentence after the greeting is the answer; thanks come after it, even in a light edit.
- Tests: 134 automated tests (+11 for `habits`); regression bank R21–R23 (chat message, habit-heavy rewrite, reply); checker reads flags from the RNN-notes.txt file too.

## 2.4.0 – 18 November 2026 – LOCKED (stable release)
- Locked after Test 05 round 2: R09 3/3 independent runs, full bank 20/20 (checker and manual review) and 123/123 helper tests (see `Test 05 - v2.4 Lock Results.md`). Locked copy and SHA-256 manifest in `Locked - v2.4.0/`.
- Lean core: SKILL.md cut from 2,730 to about 1,360 words; the detailed steps, target voice, "when not to change" and helper notes moved word for word to `references/workflow.md`; a task-to-file loading table replaces the loading paragraph.
- New `references/genre-models.md`: moves for reports, lab reports, literature reviews, abstracts, formal emails, cover letters, CV entries, personal statements, speeches, posts and thread replies.
- New `references/long-documents.md`: section maps, word budgets by document type, running record, consistency checks, per-section counting.
- New `references/citation-styles.md` and `scripts/mdh_refs.py` 0.1.0: DOI → APA 7, Harvard, IEEE, MLA 9, Chicago author-date or ISO 690 references and RIS files; never invents missing fields; APA sentence-case warning; refuses to overwrite RIS files. Default style for new academic text: APA 7.
- New `references/voice-profile.md` and helper `style` command (mdh_text 0.1.5-dev): sentence-length band, linker habits, contractions (possessives excluded), first person, spelling variety, punctuation profile.
- New `INSTALL.md` for the Claude app (zip upload) and Claude Code.
- Tests: 123 automated tests (109 + 9 mdh_refs + 5 style); regression bank extended to 20 cases (R13–R20 for genres, citations, long documents, voice) with an automatic output checker; lock rule now requires 3/3 independent runs.
- Qualifier rule (after Test 04): a sourced figure appears only with every qualifier its source attaches (scope, subgroup, test condition, certainty), otherwise it is not used; never kept with [Check]. Claim ledger records qualifiers; Step 6 audits them.
- Test harness: test agents save the deliverable only; `check_outputs.py` strips trailing notes, tables and flags and accepts author-date citations for R09.
- Test 05 round 1: bank 20/20, R09 1/3 (cause overstatement: a NIST finding presented as caused by biased data). Not locked.
- Framing rule: the clause that introduces a citation is part of the claim; a finding is never framed as the effect of a cause, or the proof of a general scope, that its source does not state (`meaning-and-evidence.md`, Step 6 audit, facts round).
- Test 05 round 2: R09 3/3, bank 20/20.

## 2.3.0 – 17 November 2026 – LOCKED (stable release)
- Locked after Test 03: 12/12 regression cases and 109/109 helper tests pass (see `Test 03 - v2.3 Regression Results.md`). Locked copy and SHA-256 manifest in `Locked - v2.3.0/`.
- Length rule: proofreading and light edits ±10%; full rewrites of padded text up to −30% when only filler is removed, all points are kept and the shrink is reported as [Shortened]; never pad; stated limits win.
- New reporting tags: [Softened: …] for changed claim strength, [Shortened: …] for filler removal; rules against explanatory additions and hedged-prediction endings; style example 6 corrected.
- Step 0 loading check: read the needed reference files before writing (fixes P3B-01/02 from the Claude Code project).
- Step 1b content inventory: every author point and protected item listed before editing (helper `inventory` on files).
- Step 3c: dropped points are never silent – listed as [Dropped: …] (Test 02 gap G1).
- Step 3d claim ledger: claim → source → locator → ≤20-word quote; uncited facts become background, [Check] or are removed; optional Source log output (G2, G3).
- Step 6 audit: inventory coverage, overstatement check (scope, group, place, certainty, cause) and uncited-inference check.
- Helper mdh_text 0.1.4-dev: reads .docx (body paragraphs; custom heading styles via basedOn; text boxes skipped); recognises "List of references", "List of sources", "Sources", "Literature" and bold reference headings; `--exclude` is now repeatable (previously a repeated flag silently kept only the last value).
- Tests: 101 helper tests adopted from the Claude Code project + 8 new (109 total, all pass); regression bank of 12 cases in `dev-tests/regression/CASES.md`.

## 2.2.0 – 17 November 2026 – LOCKED (stable release)
- Locked by the author after Test 02 (see `Test 02 - v2.2 Results.md`): 246/250 words, 6/6 cited facts verified on official pages; author's QuillBot check (model v8.4.0) showed 0% AI on that one test – a single tool result on one text, not a guarantee.
- Locked copy: `Locked - v2.2.0/`; SHA-256 fingerprints in `Locked - v2.2.0/MANIFEST-SHA256.txt`. Any change must become a new version.
- New `references/source-grounded-method.md`: the method behind the model essay – narrow the topic to one angle; read 3–4 primary or official sources in full and build each body sentence on one finding; specificity density check; five revision rounds (facts, plain terms, structure, limits, conclusion).
- SKILL.md: Step 3b now grounds academic texts in sources; new Step 4b runs the revision rounds.
- Facts round explicitly checks for overstatement (for example, a data-centre figure presented as AI-only).

## 2.1.0 – 17 November 2026
- House style: new `references/essay-style-model.md` with the moves, habits and gold example of the author's best essay; SKILL.md now applies it to every academic or argumentative text.
- Full rewrites rebuild each sentence around the house-style moves instead of polishing generic input (A/B test lesson: v2.0 kept 44% of the original wording).
- Step 3b: adds verified figures and sources (primary/official, read in the source, cited with references) when an academic text has none; otherwise asks or marks [Add: …].
- Step 3c: protects the author's memorable lines and closing idea when cutting for length.
- Level follows the user: house-style default, "elevated" or "simple" on request.
- Note: the helper excludes a reference list only when it sits under a Markdown heading (for example `## List of references`).

## 2.0.0 – 17 November 2026
- New "one reader, one subject" principle and voice capture (writer samples; [Add: …] requests instead of invented detail).
- Patterns rebuilt: 30 habits ordered by strength (strong / weak alone), adapted from humanizer (MIT); new habits found in Test 01: linker chains, generic hedged endings.
- Fidelity: claim-by-claim check (polarity, negation scope, strength, conditions, cause, quantity, roles, attribution, additions), source modes and gap handling from MdH Writing Workbench 0.3.3-dev.
- Editing intensity levels (proofread, light edit, full rewrite, transformation, new writing).
- Word-limit targets and two-round repair; bundled `scripts/mdh_text.py` for exact counts and meaning-risk comparison on existing files.
- Education-level table added to text types.
- Scores relabelled as self-assessed estimates; caps for invented facts, lost citations, changed meaning or broken limits; no "10" for clean but unspecific text.
- Integrity: no detector targeting, no provenance stripping, no fake errors or invisible characters.

## 1.0.0 – 17 November 2026
- First version (kept in `Old versions/v1`).
