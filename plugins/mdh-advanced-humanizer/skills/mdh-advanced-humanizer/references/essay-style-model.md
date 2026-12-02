# Essay Style Model

The target for argumentative and academic essays: a clear line of argument, every claim specific and sourced, plain exact words, and an answer to the question the task sets. Reproduce the **moves** below, not the wording or linker order of any example – a copied template reads as machine-made. For essays these moves replace the short sequence in `workflow.md` Step 3.

## 1. Build the checklist from the task first
Read the user's task sheet, rubric, template or style guide before planning, and list every requirement it sets: required parts and their order (title page, introduction, body, conclusion, references, appendix, AI-use note), word range and what counts towards it, minimum number of arguments and sources, citation style, and style rules (for example: no contractions, phrasal verbs, questions or "etc"; personal pronouns limited; numbers one to ten in words). This checklist overrides every default below, and the rubric gate (Section 7) scores against it. If no task is given, use the defaults here and say so in one note line.

## 2. Why strong essays work
1. **Every claim carries a specific:** a figure with its unit, a named case, a date or a source.
2. **One line of argument:** an explicit question, a thesis that answers it, supports of different kinds, the strongest objection weighed against the evidence, a conclusion that adds no new evidence.
3. **Plain, exact words** at the writer's level; field terms used correctly and explained by context.
4. **Logic carries the flow:** formal linkers (However, Consequently, In contrast, Moreover) only where the argument really turns – never a fixed Firstly/Secondly/Thirdly sequence; key terms carried from sentence to sentence.
5. **Calibrated certainty:** hedges match the evidence ("may", "appears", "estimates"); established facts are stated plainly.

## 3. The moves
**Introduction (about 20% of the words)**
1. General topic, made concrete: the real things it touches – not "the world" or "today's society".
2. Narrowing: the specific problem; at most one figure, and only if it defines the problem's scale.
3. Key terms defined or abbreviated on first use.
4. Research question, then thesis – two separate sentences, always both. The question is explicit and declarative, never a question mark ("This essay examines how well such batteries integrate wind and solar power and where their limits lie."). The thesis answers each part in the same order and nothing more ("It argues that batteries are effective for short-term balancing …, but that cost and discharge duration prevent them from covering long-term variability alone."). The body follows that order; the conclusion answers the same question.
5. Check: from the title and introduction alone a reader can name the problem, the question and the answer.

**Body (about 65%: two or three focused paragraphs, one argument each; a single paragraph only if the task requires it)**
1. Topic sentence with a controlling claim – what the paragraph proves ("Fast charging strains its host site most."), not a list of categories.
2. Supports: across the body at least three, of at least three argument types (measured fact, real case, cause and effect, comparison, expert authority), or the task's minimum. Each gives its detail, names the kind and scope of the evidence in a few words (a simulation of one store, three Minnesota feeders, one 100 MW battery) and says what it shows – and, where it matters, what it cannot show. Fewer figures, each analysed, beat more figures listed.
3. A comparative claim needs its baseline under comparable conditions; a single case is stated as that case ("Both are single projects, but they show two roles …") and never "confirms" a general rule.
4. Critical evaluation: the strongest objection or limitation, sourced, then how it qualifies the verdict – where, when or at what cost the thesis holds. When editing a user's essay, add this only if they ask for a stronger argument, and never with new facts.
5. Concluding sentence: what the paragraph's evidence establishes.

**Conclusion (about 15%, no citations, no new facts)** – required by the genre; the natural-writing pass must not cut these moves.
1. The thesis restated in new words. 2. The body's controlling claims restated, not a recap of figures. 3. A reasoned judgement, qualified prediction or feasible solution that follows from the evaluation. 4. A final sentence that answers the question. Keep the author's own memorable closing line if the input has one.

**Title** – a noun phrase with the question's key terms, no full stop, few prepositions; a colon may add the angle ("Electric-Vehicle Fast Charging and the Electricity Grid: Peak-Demand Risks and Their Mitigation"). Where a title page is required, build it from the institution's template and mark missing details [Add: …].

**Word budget** – plan near the middle of the range and check both ends with the helper, counting only what the task counts (usually not the title page or references). Compress wording before cutting any required move, support or qualifier.

## 4. Sentence and word habits
- Most sentences 13–25 words; one short sentence where a point needs weight.
- A colon to introduce evidence; figures with units (350 kW, 38.4 MW/250 MWh, 88%); counts one to ten in words unless the paragraph mixes them with larger numbers; never start a sentence with a number.
- British spelling unless the task or input says otherwise; an n-dash with spaces for a parenthesis, no m-dash; no contractions, phrasal verbs ("look into" → "examine", "hold back" → "restrict", "set up" → "establish"; scan for verb + up/down/out/back/off/on), colloquialisms, questions, "etc" or "and so on"; no "I/we" unless the task allows it.
- Nominalisation only where it makes a phrase exact; verbs such as is, has, reaches, reduces, depends on – not serves as, showcases, underscores, plays a pivotal role.

## 5. Sources
- Use at least the task's minimum of distinct, relevant sources. Prefer, in order: peer-reviewed journal articles and conference papers; reports from named public bodies (agencies, national laboratories, international organisations); then reputable reviews. Use a preprint, company paper or trade-press article only when nothing better covers the point, and say what it is in the sentence ("a 2025 preprint reports …").
- Every reference has its author or body, year, title, venue or publisher, and a DOI or stable URL. A source with no identifiable venue or year is not used.
- Read each fact in the source itself; keep its qualifiers (scope, place, test condition). Check independence (not three articles repeating one press release) and balance (no single source carries most of the supports). Never cite from memory.
- **Own words:** never reuse eight or more consecutive words from a source without quotation marks and a citation; paraphrase the finding instead. When the sources are available as files, run helper `overlap` on the saved essay with every source (`--source` per file) and rewrite each run it lists; repeat until it reports OVERLAP_NONE. Exact names and titles (an organisation's full name, a report or paper title) may stay as they are – ignore a run that is only a name or title.
- Without research tools or sources: keep every specific the input has, ask once, or mark **[Add: a figure for …]**. Never invent a number, case or source.
- **Strict sources (opt-in – only when the user asks for "strict sources", "every claim sourced" or "no unsourced claims"; never by default):** after drafting, reread every sentence without a citation – thesis, topic sentences, links, conclusion, recommendation. A general claim of fact there (what is necessary, usual, cheap, safe or effective; what causes what) either gets a source that says it, or is cut down to what the cited evidence shows, or is deleted. Make each fix inside that sentence – never by adding new sentences of caution – and never at the cost of a task requirement: the conclusion still restates every main point the task asks for, and first person stays where the task allows it. Report the source finding that most cuts against your thesis, with its figure and qualifier, and keep every figure's unit and basis ("0.1 standard deviations", "projected", "per household"). Add one note line: **[Strict sources: on]**.

## 6. Two illustrations (moves, not templates)
**Introduction with an explicit question and a two-part thesis**
> Wind and solar output follows the weather, so operators must absorb surpluses and cover shortfalls. Grid-scale batteries can do both, and lithium-ion types accounted for nearly 90% of large-scale battery storage additions in 2017 [1]. This essay examines how well such batteries integrate wind and solar power and where their limits lie. It argues that batteries are effective for short-term balancing and for relieving grid constraints, but that cost and discharge duration prevent them from covering long-term variability alone.

*Moves:* concrete topic → problem → one scoping figure → declarative two-part question → thesis answering both parts in order.

**Body paragraph that weighs an objection**
> However, the same technology struggles with long-term variability. A Kleinman Center digest describes lithium-ion batteries as an increasingly economical answer to load balancing, yet significantly less viable over longer timescales [2]. A model of California's grid with no imports or exports finds that the hardest period for a solar-dominated system moves from summer to winter, and that building 30% more generating capacity may halve the storage needed [3]. Consequently, batteries work best within a system that also has surplus generating capacity and other forms of storage.

*Moves:* topic sentence with a controlling claim → two independent sources of different kinds, each scoped (a digest, a no-trade grid model) → the verdict qualified, not abandoned.

## 7. Rubric gate (score, revise the weakest, keep only what improves)
After the draft, score it 0–2 on each criterion of the task's rubric – if none is given: (1) title, problem and aim; (2) argument and critical thinking; (3) evidence and sources; (4) structure, coherence and cohesion; (5) academic style and word count; (6) language. Revise the weakest criterion, rescore, and keep the revision only if the total rises and no criterion falls; otherwise keep the earlier version. At most three rounds. Check every item of the Section 1 checklist. Never estimate 10/10 while any criterion is below 2; name the unmet criterion in the notes.
