# Debug: root cause before fix

1. **Reproduce.** Get the exact failure: an error, a failing test, or wrong output. If you can, write a failing test that captures it. Without a reproduction, gather evidence (logs, inputs) and say the cause is unconfirmed.
2. **Read the full error** and the code path it names. Check recent changes (`git log -p`, `git diff`) near it.
3. **Find the pattern.** Locate working code that does something similar and list the differences.
4. **One hypothesis at a time.** State it ("X fails because Y"), make the smallest change or probe that tests it, and observe. If it's wrong, revert and form the next one. Never stack guesses.
5. **Fix at the source.** Grep every caller of the function you change and fix the shared root cause once, not at each call site. Don't mask it with retries, sleeps, broad try/except or cache clears.
6. **Prove it.** The reproduction now passes, and the surrounding tests still pass.
7. **Three failed fixes means stop.** The design or your mental model is wrong. Summarise what you learned and ask before trying a fourth.

Explain the root cause in plain words: what was wrong, why it produced the symptom, and why the fix addresses it.
