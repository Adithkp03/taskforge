# TaskForge technical write-up (Team Vanquishers)

## Goal
Generate coding tasks that are **working** (run end to end), **accurate** (provably valid, with evidence), and **varied** (not one template repeated).

## Pipeline
1. **Analyse.** Run each seed's test suite 3 times in an isolated copy; keep only stable passing tests. Trace which tests cover which functions (`pytest_tf.py`, per-test coverage and call tracing).
2. **Mutate.** `mutate.py` edits source at byte offsets found through the AST and tokens. Operators: compare boundary, compare flip, arithmetic swap, boolean swap, constant off-by-one, boolean literal, condition negation, return negation, plus function body removal for implement tasks. Every mutant must still parse. Edits in one task never overlap.
3. **Select.** For a candidate function, pick 1 to k sites with a per-attempt seeded RNG. Keep a mutant only if at least one covering test fails. Difficulty comes from k, function complexity and number of failing tests.
4. **Hidden tests.** `gentests.py` records real call inputs from the traced tests, perturbs them with a seeded RNG, and uses the correct code as oracle (differential tests). These are never shown to the solver and add coverage beyond the visible suite.
5. **Statement.** `stmt.py` writes the task text deterministically from facts (failing tests, observed error messages, docstring). It never quotes the fix.
6. **Validate.** `validate.py` runs, for each task:
   - hidden tests pass on the reference, twice (determinism);
   - fail-to-pass tests are stable over 2 runs; pass-to-pass tests still pass;
   - the unsolved state really fails (null solution does not pass);
   - 8 seeded mutants of the reference: the suite must kill at least 40%, otherwise the tests are too weak to judge a solver;
   - the statement does not contain removed (solution) lines;
   - timeouts and hangs reject the task.
7. **Evaluate.** `evaluate.py` applies a solver, restores pristine tests, installs hidden tests, and scores resolved only if all fail-to-pass pass and nothing breaks.
8. **Report.** `report.py` writes an HTML and JSON evidence report with variation metrics (operator entropy, distinct functions, statement similarity) and solver results.

## Determinism
Everything is seeded (`--seed`), cached per attempt, and ordered. `content_sha256` in the manifest hashes all task files. Two independent fresh runs of the same seed gave the same hash (`repro.json`).

## Safety of the runner
Each test run is a subprocess in its own process group with a wall-clock limit and a per-test timeout; on expiry the whole group is killed. Solvers cannot edit tests: they are restored before scoring.

## Validator negative tests
`tests/test_validator_negative.py` feeds the validator a task with no bug and a task whose statement leaks the fix; both must be rejected. The second test found a real weakness (the leak check ignored short lines), which was fixed (threshold lowered, import lines exempt).

## Limits
- Python only, three seeds, pytest-based.
- The search solver is a simple baseline, not a strong agent; it cannot do implement tasks.
- The yield of 62 of 72 requested tasks comes from candidates rejected for no failing covering test or timeouts.
- The optional LLM solver is untested at scale.

## Extending
Add a folder under `seeds/` and an entry in `seeds.json` (tests path, source globs, pythonpath), then run the pipeline.
