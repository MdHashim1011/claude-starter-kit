# Voice Profile

A voice profile lets the skill write in one person's own style across many tasks. The skill cannot remember between conversations, so the profile is a short text the user keeps and pastes or uploads with future requests.

## Build a profile
1. Ask for 2–3 samples of the user's **own** writing (500+ words in total; texts written without AI help are best).
2. If the samples are files, run `python -I "<skill folder>/scripts/mdh_text.py" style --file "<sample1>" --file "<sample2>"`. Otherwise estimate the same measures by reading.
3. Read the samples for habits the numbers miss: favourite openings, typical transitions, how they introduce evidence, words they often use, words they never use, tone (direct, cautious, warm), how they end paragraphs.
4. Return the profile in this format and tell the user to save it:

```
VOICE PROFILE – [name] – [date]
Spelling: British | American        Person: impersonal | first person in [genres]
Sentences: mean [n] words (sd [n]); [n]% under 12; [n]% over 25
Paragraphs: about [n] words
Linkers: starts [n]% of sentences; prefers [list]; avoids [list]
Punctuation: semicolons [rare/often]; colons [..]; dashes [none/en dash]; parentheses [..]; Oxford comma [yes/no]
Contractions: [none / informal texts only / often]
Typical openings: [examples of the writer's own sentence openings]
Evidence style: [e.g. "states the figure first, then the source"]
Favourite words: [..]        Never uses: [..]
Tone: [two or three words]
```

## One profile per genre
People write emails, essays and messages differently. When samples cover more than one genre, build a separate profile for each (for example "academic" and "email"), from at least 300 words of that genre, and use the one that matches the task. Head each profile with its genre: `VOICE PROFILE – [name] – [genre] – [date]`.

## Use a profile
- Match its sentence length band, linker habits, punctuation, person and typical openings; the profile overrides the skill's default voice.
- The profile never overrides facts, the user's explicit instructions, institution rules or the genre's required structure.
- Do not copy errors from samples into new text (spelling or grammar mistakes are not part of the voice).
- If the request conflicts with the profile (for example a formal report for someone who writes casually), keep the genre's register and the profile's rhythm and word choice where they fit; mention the trade-off in one line of the notes.
- **Check the match** when the sample and the draft are files: `python -I "<skill folder>/scripts/mdh_text.py" style --file "<sample>" --compare "<draft>"` lists each habit (sentence length and spread, linker openings, contractions, first person, semicolons, colons, dashes, spelling) with whether the draft is within the writer's band. Fix only differences a reader would notice, never at the cost of facts, clarity or the genre's rules. It is a description of style, not a detector or quality score.
- Never use a profile to imitate a real person other than the user, or to make text appear written by someone who did not write it.
