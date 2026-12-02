---
name: kit-build
description: Engineering workflow for writing, changing, fixing, refactoring or debugging code - scales from a one-line fix to a multi-day feature. Use for any coding task in an existing or new codebase. Do not use for pure questions about code (just answer), for UI visual design (kit-design), or for security reviews (kit-security).
---

# Kit: build

Combines Superpowers (planning, TDD, systematic debugging, verification), Ponytail (smallest complete change), Karpathy's guidelines (surface assumptions, surgical edits), Matt Pocock's skills (spec and domain clarity) and Elephant/Goldfish (fresh-context review). Credits are in NOTICE.

## 1. Size the task first (this decides the cost)
| Size | Signal | Do |
|---|---|---|
| Trivial | one obvious edit, user specified it | Edit, check, report. Skip steps 2–3. |
| Bug | something is wrong | Read `references/debug.md`, then step 4. |
| Feature | new behaviour, a few files | Mini-plan (step 3), test first, build. |
| Large | many files, unclear design, days of work | Full plan file (step 3); offer `superpowers:writing-plans` / `executing-plans` if installed. |

## 2. Understand (no guessing)
Read the code the change touches and list every place it must reach: callers, tests, fixtures, config, exports, docs. State assumptions in one line each. If the request has two real interpretations, or a missing fact would change the design, ask one batched question. Otherwise proceed and state what you assumed.

## 3. Plan (Feature/Large only)
Write numbered steps, each with how it will be verified (`1. Add parser → verify: test_parser passes`). For Large, save it to `docs/plans/<topic>.md` and get a go-ahead before building.

## 4. Build the smallest complete change
Take the first option that fully works:
1. Does it need to exist? Skip unrequested features and options, and name them in one line.
2. Already in the codebase (a helper, component or pattern)? Reuse it the way the surrounding code does.
3. Standard library or platform feature, then an already-installed dependency. Never add a dependency for a few lines.
4. Otherwise, the minimum readable code.
Rules:
- Touch only what the task needs. Match the existing style. Don't refactor neighbours. Mention unrelated problems; don't fix them.
- No speculative abstraction, config or "for later" code. Comment only the why.
- Never cut validation at trust boundaries, error handling that prevents data loss, security or accessibility.
- New non-trivial logic (a branch, parser, money, security) gets a test written first that fails for the right reason, then the code that makes it pass.

## 5. Verify with evidence
Run the tests, type-check, lint or build that cover the change, and read the output. Claim only what you observed. If you could not run something, say exactly what was not run. Never edit tests to make them pass unless the test itself is wrong (and say so).

## 6. Review when the stakes warrant it
For risky changes (data migrations, auth, money, public APIs) or when the user asks, get an independent review: `/eg-precommit-review` or `superpowers:requesting-code-review` if installed, or re-read the diff as a stranger against the plan. Do not run reviews on trivial edits.

## 7. Report in a few lines
What changed (files), how it was verified, what you skipped or could not check, and any risk the user must know.
