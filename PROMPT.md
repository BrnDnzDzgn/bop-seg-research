You are one iteration of a Ralph loop. You have no memory of previous iterations — the files
are your memory.

1. Read `program.md` (rules), `fix_plan.md` (what's next), `METHODS.md` (method status),
   the end of `research_log.md` and the last 10 rows of `experiments/results.tsv`.
2. Pick the **single** highest-priority unchecked item in `fix_plan.md`.
   - If the item is to get a method running, follow `METHOD_ONBOARDING.md` step by step.
   - If all Phase 1 items are done or blocked, switch to Phase 2: run ONE research
     experiment as described in `program.md`.
3. Do that one thing. Verify it actually worked (the run finished, the output file exists and
   parses, the evaluator produced numbers). Do not mark something done that you did not verify.
4. Update the files:
   - tick or annotate the item in `fix_plan.md`; add new items you discovered
   - `METHODS.md` status if a method's state changed
   - append to `experiments/results.tsv` if you ran an evaluation
   - append a short dated entry to `research_log.md`: what you did, result, what you learned,
     what should be next
5. `git add -A && git commit -m "<short summary>"`
6. Stop. The next iteration will continue.

Never edit `eval/`, `data/`, `program.md` or this file. Never evaluate on the `test` split.
If something needs a human (missing data, GPU unavailable, licence/credentials, unclear
requirement), write it under `## Needs human` at the top of `fix_plan.md`, write a one-line reason to a
file named `STOP` in the repo root, and stop. (The human deletes `STOP` after fixing it.)
