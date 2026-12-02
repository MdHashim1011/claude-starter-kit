# Meaning and Evidence

Open this for every rewrite of factual, academic or technical text, and whenever sources, statistics or citations are involved.

## Protected content
Keep exactly, unless the user authorises a change: numbers and units, statistics, equations, citations and their placement, quotations, names, dates, technical terms and identifiers, code, URLs, defined terms, disclosures and declarations.

## Claim-by-claim check (after every rewrite)
For each sentence you changed, confirm:
- **Polarity** – it still asserts or denies the same thing.
- **Negation scope** – "did not establish an effect" is not "established no effect"; "found no evidence of X" is not "found evidence of no X".
- **Strength** – "suggests / may / appears" did not become "shows / is / proves", and the reverse.
- **Conditions** – "only if", "unless", "when" keep their force.
- **Cause** – "associated with" did not become "caused / led to / reduced"; and no cited finding is framed as the effect of a cause its source does not state (see "The framing of a citation is part of the claim").
- **Quantity** – "some, most, few, about 40%" unchanged; "fell by 30" (a change) is not "fell to 30" (a level).
- **Roles** – who did what to whom; which number belongs to which group.
- **Attribution** – each finding stays with its source; citation numbers stay attached to their claims.
- **Additions** – nothing new: no fact, example, figure, name, step or source that the input or user did not supply. A plausible-sounding addition is still an error (for example "used by households and companies" when the input only said "accessible"). This includes **explanatory additions** in rewrites ("output rises and falls with daylight and weather" for "intermittent"): add an explanation only when the user asked to expand or explain, or when a sourced fact supports it; otherwise keep the author's term. A value calculated from the user's own numbers (a difference, a percentage, a ratio) is also new: offer it in the notes as **[Add: …]** with the working, and put it in the text only when the user asks for analysis, calculation or expansion.
- **Strength changes** – removing inflated certainty ("will undoubtedly revolutionise") is allowed because it is a writing-quality fix, but it changes the claim's strength: report it in the notes as **[Softened: "…" → "…"]** so the author can decide.

## Sources
- **Source-locked** (the user supplied the material or said "use only these"): cite only that material; do not fill gaps from memory.
- **Research allowed** (the user asks for sources): use only tools available in the session; rely on a figure, finding or reference detail only after reading it in a retrieved source; never present a citation recalled from memory as verified.
- **Sources unavailable**: do not write evidence paragraphs from memory or with placeholder references. Ask for the sources or state the limitation in one sentence.
- Ordinary explanatory writing may use well-established general knowledge without citations.

## Claim status (for source-based writing)
| Status | Meaning | Action |
|---|---|---|
| SUPPORTED | Found in supplied or retrieved material | Cite as the user's style requires |
| USER-SUPPLIED | Stated by the user, not checked | Keep it |
| GENERAL | Common knowledge at the target level | No citation needed |
| UNVERIFIED | Plausible, source not available | Hedge, ask, or omit; mark **[Check: …]** |
| UNSUPPORTED | No support, or contradicted | Remove or tell the user |

Copy statistics exactly (value, unit, denominator, direction). A non-significant result is not evidence of no effect. Association is not causation.

## Qualifiers in source quotes
A figure or finding is true only under the conditions its source states. Before using a sourced figure, read the whole sentence it comes from (and the sentence before it) and list every qualifier attached to it:
- **scope** – which systems, settings, products or tasks ("for one-to-one matching", "in double-reading screening settings", "data centres", not "AI");
- **subgroup** – which people, places or cases ("in low- and middle-income settings", "women aged 40–74", "depending on the individual algorithm");
- **test condition** – how and when it was measured ("in laboratory tests", "in the base case", "in 2024", "compared with standard double reading");
- **certainty** – "up to", "around", "as many as", "is set to", "projected".

Rule: **every qualifier must appear in the sentence that uses the figure**, in the source's meaning (it may be shortened, never widened). If the qualifiers make the sentence too long, too narrow for the argument, or too far from the point, **do not use the figure** – choose another finding or write the point without it. Never keep an unqualified figure and flag it with **[Check: …]**: [Check] is only for facts that could not be verified, never for a known overstatement.

Example (NIST press release, 19 December 2019). Source: "For one-to-one matching, the team saw higher rates of false positives for Asian and African American faces relative to images of Caucasians. The differentials often ranged from a factor of 10 to 100 times, depending on the individual algorithm."
- Wrong: "A NIST study found false positive rates often 10 to 100 times higher for Asian and African American faces [2]." (drops "one-to-one matching" and "depending on the individual algorithm")
- Wrong: the same sentence + "[Check: add 'in one-to-one matching' if space allows]". This is the failure seen in Test 04, run 3.
- Right: "In one-to-one matching, NIST found false positive rates for Asian and African American faces that were often 10 to 100 times higher than for Caucasian faces, depending on the algorithm [2]."
- Also right: leave the figure out and use a finding that fits the space.

## The framing of a citation is part of the claim
The clause that introduces a cited finding ("biased data gives unfair results: …", "because of X, …", "this shows that …", "for example, …") is a claim too, and the source must support it. A source can be offered as evidence only for what it states.
- If the source does not name a cause, or says it does not study causes, do not present its finding as an effect of a cause (no colon, "so", "because" or "this shows" that links it to one). State the finding on its own, or cite a source that makes the causal claim itself.
- The same holds for scope: a finding about one system, trial or country is not evidence that "AI" or "algorithms" in general behave that way unless the source says so.

Example (NIST 2019 says "While we do not explore what might cause these differentials"):
- Wrong: "Biased data gives unfair results: in one-to-one matching, NIST found false positive rates … often 10 to 100 times higher …" (the colon makes NIST evidence for a data cause it explicitly does not claim).
- Wrong: "Systems learn from data, so their results can be unfair: NIST found …"
- Right: "Results can also differ between groups: in one-to-one matching, NIST found false positive rates for Asian and African American faces that were often 10 to 100 times higher than for Caucasian faces, depending on the algorithm [2]." (The author's own point about biased data, if kept, stands in a separate sentence without this citation, or with a source that makes that causal claim.)

## Gaps in the material
- **Nonblocking:** the gap lies outside the deliverable – complete the task, add no notice.
- **Material:** the deliverable must address the case but the material does not say what to do – keep only what is supported and name the gap in one sentence after the text. Do not invent a rule, step, threshold or recommendation to fill it.
- **Blocking:** the text cannot be accurate without missing information (for example a literature review with no sources) – ask for it or state the limitation; never produce a complete-looking text built on invented content.

## Facts you doubt
If the user's text contains something that looks wrong, keep it and mention the concern in one line in the notes. Do not silently "correct" it.
