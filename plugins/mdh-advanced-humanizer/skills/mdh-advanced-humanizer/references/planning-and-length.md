# Planning and Length

## Content plan (new writing and full rewrites)
Generic writing usually fails at the level of content: an opening that restates the prompt, paragraphs that repeat one idea at different lengths, and an ending that adds nothing. Before drafting, make a short internal plan (do not show it unless asked):
- **Purpose** – what the reader should understand, decide or do afterwards.
- **Reader** – who they are and what they already know.
- **Core** – the main claim as a claim, not a topic ("SiC devices waste less energy than silicon, but cost slows adoption", not "SiC devices").
- **Paragraphs** – for each: its job, the one new piece of information it adds, its evidence (source, user material, or general background), and a rough word share.
- **Limits** – the caveat or counter-point that must appear, and where.
- **Not available** – facts the task needs that were not supplied. Ask, mark **[Add: …]**, or leave out. Never invent them.

Paragraph jobs: frame (a specific angle, not the prompt restated), define, explain how, example, evidence, compare, counter-point, evaluate, method, result, limitation, recommendation, conclusion.

### Check the plan
1. Each paragraph adds different information; merge any two that overlap.
2. The opening says something the prompt did not.
3. The ending has a job: academic conclusion (restate + summarise + judgement or prediction, no new evidence), recommendation, decision, answer, or the last concrete point.
4. Every factual point has a source or is genuine general knowledge.
5. Kinds of support differ (fact or figure, example, cause and effect, authority) where the genre is argumentative.
6. Word shares fit the target length.

## Word limits
Clarify before drafting: exact, maximum, minimum, range or approximate; what is excluded (title, headings, references, captions, quotations) under the user's rules; the counting convention if named. If exclusions are not stated, exclude the title and reference list and say so in the notes.

| Constraint | Aim for |
|---|---|
| Maximum N | 93–98% of N |
| Minimum N | 102–107% of N |
| Exact N | N |
| Range | the middle |
| About N | within 5% |

**No limit stated:** proofreading stays within ±10% of the input. Light edits ("polish", "make it clearer") also stay within ±10%, except that filler phrases (`natural-writing-patterns.md` 31) may go; every sentence that carries a point, a fact or the writer's voice stays – tightened, not deleted – unless the user asks to shorten (offer optional cuts in the notes instead). A full rewrite of padded text may end up to 30% shorter, but only when the removed words are filler (empty openings, signposts, rhetorical questions, inflated closers, repeats), every inventory point is kept, and the notes say **[Shortened: N% – filler removed]**. If a full rewrite would fall more than 30% below the input, keep more of the author's own content rather than padding, and report the result.

**If over:** cut announcements and recaps → repeated explanation → wordy phrasing → secondary examples. **If under:** deepen the weakest point → add an example from the user's material → state a limitation. Never cut protected content, required caveats, negations, conditions or citations; never pad with repetition or invented facts. Stop after two repair rounds; if still outside the limit, deliver the closest faithful version and say so in one sentence.

**Reaching an exact or minimum count:** add length only from the author's own material – keep or restore words, clauses and details the edit had cut ("fallen dramatically", a qualifier, an example the input gave). Never add a new claim, inference, evaluation or explanation ("so other sources supplied the rest", "the advantages are clear") to reach a number; when shortening, the original always holds enough material, so restore the author's own words until the count is exact: details, qualifiers and examples first, then neutral phrasing the author used ("over the past decade"); never a stack of linkers, and never attach the author's own claim to a cited or reported view; never restore hype ("pivotal role", "revolutionise"), staged questions or stock endings ("In conclusion, the answer is simple"). Only when lengthening beyond what the author's material covers, deliver the nearest honest length and report the gap.

**Counting:** in conversation, count carefully and label it an estimate. If the text exists as a file, run `scripts/mdh_text.py budget` on that file and report its `count`, `status` and `convention` exactly. Re-run after any later edit.
