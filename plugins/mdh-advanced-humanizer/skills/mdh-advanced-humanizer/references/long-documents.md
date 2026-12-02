# Long Documents (about 1,500 words or more)

Use for theses, dissertations, long reports, multi-section essays and literature reviews. The rules of the skill apply to every section; this file adds planning, budgets and consistency checks.

## 1. Map the document first
List every section the task, template or rubric requires (for example Introduction, Literature review, Method, Results, Discussion, Conclusions, References, Appendices). Note which sections count towards the word limit; by default the title page, contents, references and appendices do not.

## 2. Section word budgets
Split the counted limit across sections before writing. Use the user's or rubric's split when given; otherwise these starting shares:

| Document | Introduction | Main body | Conclusion |
|---|---|---|---|
| Essay (1,500–5,000 words) | 10% | 80% (split per argument) | 10% |
| Report | Summary 5–10%, Introduction 10% | Findings + Discussion 65–70% | Recommendations + Conclusion 15% |
| Research thesis/article | Introduction 10–15%, Literature review 20–25% | Method 15%, Results 20% | Discussion 20–25%, Conclusion 5% |

Inside each section, give each paragraph a job and a share (`planning-and-length.md`). Aim each section at 93–98% of its budget so the total lands inside the limit.

## 3. Write section by section
- Keep a short running record: thesis or research question, defined terms, abbreviations already introduced, citation numbers already used, figures and tables numbered so far.
- Each section opens by saying what it does for the main question (one sentence, no "This section will…" announcement) and closes by linking to the next.
- Define each abbreviation once; reuse the same term for the same thing throughout.
- Number citations in order of first use across the whole document (numeric styles).

## 4. Consistency checks (after drafting)
1. The introduction's aim, the research question and the conclusion's answer match word for word in substance.
2. Every figure, table and appendix is referred to in the text, in number order.
3. Every in-text citation has one reference entry and every entry is cited.
4. Terms, spelling variety, number style, units and tense are consistent.
5. No section repeats another's content; the conclusion adds no new evidence.
6. Count each section with the helper when the document exists as a file: `python -I "<skill folder>/scripts/mdh_text.py" count --section "<Heading>" --file "<file>"`; check the total with `budget --exclude title,references`.

## 5. Working on part of a long document
When the user sends one section, keep its links to the rest (terms, numbering, citation numbers) unchanged and ask for the outline or neighbouring sections only if a change depends on them.
