# Third-Party Notices

## humanizer (MIT License, Copyright (c) 2025 Siqi Chen)
`references/natural-writing-patterns.md` adapts, in new wording, the pattern families and working method of *humanizer* v3.1.0 (staging, rhythm by rule, inflation, formatting, chat leftovers, wrong reader; strength ordering; "when not to act"). That project credits Wikipedia's "Signs of AI writing" (WikiProject AI Cleanup). No text was copied verbatim.

MIT License – Permission is hereby granted, free of charge, to any person obtaining a copy of this software and associated documentation files (the "Software"), to deal in the Software without restriction, including without limitation the rights to use, copy, modify, merge, publish, distribute, sublicense, and/or sell copies of the Software, and to permit persons to whom the Software is furnished to do so, subject to the following conditions: The above copyright notice and this permission notice shall be included in all copies or substantial portions of the Software. THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND.

## MdH Writing Workbench 0.3.3-dev (MIT License, Copyright (c) 2026 Md.Hashim)
`scripts/mdh_text.py` started from v0.1.3-dev and was extended to v0.1.4-dev (.docx input, more reference headings, repeatable `--exclude`), v0.1.5-dev (`style`) and v0.1.6-dev (`habits`). The development test suite (outside the skill folder) adapts 101 helper tests from the MdH's Advanced Humanizer Claude Code project (MIT, Md.Hashim) and regression cases from its defect registers. `references/meaning-and-evidence.md`, `references/planning-and-length.md` and the education-level table adapt that project's rules.

## Reference data
`scripts/mdh_refs.py` requests public CSL-JSON metadata from doi.org (DOI content negotiation) only when the user supplies a DOI. Reference-style patterns in `references/citation-styles.md` are summaries written for this skill, not copies of any style manual.

## Not used
Turnitout-Humanizer and watermarks-remover were reviewed and nothing was taken from them (detector bypass, invisible-character tricks, provenance and watermark removal, watermark-stealing tooling).
