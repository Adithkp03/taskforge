# FeatureForge technical document

Challenge 1, Coding Task Factory. Team Vanquishers.

## 1. What it produces

Harbor 0.25 task packages for **new feature development** on one allowed repo (pallets/click 8.5.1,
commit `cf19179e8e2fd54c601378cec9e0d21bb12b6fb1`). Eight tasks are delivered; the pipeline can make more
(`--n`). Each task is tagged to the commit in `task.toml` (`base_commit`, 40 characters) and its Dockerfile
checks out that commit and asserts the hash.

## 2. Pipeline

1. **Baseline.** Clone click, check out the pinned hash, refuse any mismatch, run the full suite
   (2400+ tests) and record the passing set and a public-API inventory. The repo is never modified.
2. **Propose** (LLM). Given a focus module, the API inventory and the already-accepted features, design one
   feature: title, exact new public names, 4 to 8 testable behaviours with exact outputs and error messages.
   Rules in the prompt: new functionality only (no bug fixes), edits under `src/click` only, offline, 25 to 120 lines.
3. **Implement** (LLM). Search/replace edits to `src/click` plus a pytest file `tests/test_tf_<slug>.py`.
   Up to 5 refinement rounds; the failed gate's reason and log go back to the model as feedback.
4. **Validate** (deterministic, no LLM). An attempt is rejected unless all of these hold:
   - edits apply, diff has at least 15 added lines, tests parse and use no network or subprocess;
   - **oracle**: full suite with reference applied is green and no baseline test regresses;
   - **flaky check**: the new tests give identical results on a second run;
   - **nop**: on the untouched commit at least 4 new tests fail (fail_to_pass);
   - **novelty**: new public names do not exist in click at the base commit or upstream HEAD;
   - **mutation check**: mutate lines added by the reference patch; at least 50 percent of mutants must be
     killed by the new tests when 4 or more mutants are tried (guards against vacuous tests).
5. **Instruction** (LLM, then deterministic checks). The model writes `instruction.md` from the spec, the
   hidden tests' string literals and the new names. Checks reject a draft that omits a new public name, copies
   an implementation line, or leaves out an error text the tests match. Up to a few redrafts.
6. **Export.** Writes the Harbor layout above, with `fail_to_pass.json`, `pass_to_pass.json`, `test.sh`,
   `solve.sh`, Dockerfile and `task.toml`.

## 3. Validation

Official contract: `harbor run -a nop` must give reward 0.0 and `-a oracle` reward 1.0.
`scripts/run_validation.sh` runs exactly that in Docker. In our build sandbox Docker was not available,
so we ran `scripts/replay_validation.sh`: it executes each task's own `tests/test.sh` and
`solution/solve.sh` on a fresh checkout of `base_commit`. Result (all eight tasks): nop 0.0, oracle 1.0
(`evidence/replay_validation.txt`, `out_click/validation_matrix.json`). `harbor lint` on harbor 0.25.0:
no errors; one warning per task that the verifier shares the agent sandbox (`environment_mode = "shared"`),
which is how the tests are copied in (`evidence/harbor_lint.txt`).

| task | fail_to_pass tests | mutants killed / tried | nop | oracle | blind solver |
|---|---|---|---|---|---|
| click-feat-01-strict-option | 7 | 7 / 11 | 0.0 | 1.0 | 0.14 |
| click-feat-02-multi-choice-prompt | 9 | 4 / 8 | 0.0 | 1.0 | 0.78 |
| click-feat-03-help-section-divider | 10 | 13 / 14 | 0.0 | 1.0 | 1.00 |
| click-feat-04-exc-chain-metadata | 9 | 7 / 7 | 0.0 | 1.0 | 0.00 |
| click-feat-05-email-param-type | 13 | 9 / 9 | 0.0 | 1.0 | 1.00 |
| click-feat-06-terminal-spinner | 6 | 4 / 5 | 0.0 | 1.0 | 0.00 |
| click-feat-07-restricted-choice | 6 | 6 / 8 | 0.0 | 1.0 | 1.00 |
| click-feat-08-clirunner-stream-selecto | 8 | 10 / 10 | 0.0 | 1.0 | 1.00 |

Funnel: 15 feature specs, 89 implementation attempts, 8 accepted. Reject reasons across the 81 rejected attempts: oracle fails its own tests 27, no new tests collected 18, edit failed to apply 9, weak tests (mutation) 9, too small 5, name already exists upstream 4, test syntax error 4, regression 3, exception 2 (`out_click/attempts.jsonl`).

**Blind solver.** As a difficulty signal we gave Gemini flash-lite only `instruction.md` plus the source of the relevant `src/click` files, took one
single-shot patch (no iteration, no test feedback) and scored it with the same verifier. Rewards of 0.14, 0.78, 1.0, 0.0, 1.0, 0.0, 1.0, 1.0 show the set spans easy to hard.
The score is the fraction of fail_to_pass tests passed when no pass_to_pass test breaks.

## 4. Models and tools declared

- **LLM: Google Gemini API, free tier, no billing.** Model chain tried in order, falling back on rate limit
  or error: `gemini-3.5-flash-lite`, `gemini-flash-lite-latest`, `gemini-3.1-flash-lite`
  (`featureforge/llm.py`, `FF_MODELS`). Used for: feature proposal, reference implementation and tests,
  instruction writing, and the blind-solver check. Gate decisions never use an LLM.
- Tools: Python 3.12, pytest 8.4.1, Harbor 0.25.0 (lint, run), git, Docker (judge side), `uv` for the venv.
- No other models, services or datasets. Task content is generated from the pinned click source only.

## 5. Limits

- **Docker not run by us.** The nop/oracle numbers above come from the local replay of the same scripts, not
  from `harbor run` in Docker (no Docker in our sandbox). Please run `scripts/run_validation.sh`.
- The organizer's own `task.toml` template was not available to us; `task.toml` follows Harbor 0.25 schema 1.4
  and passes `harbor lint` apart from the shared-verifier warning. `author_email` is a placeholder.
- Instructions were checked automatically (names, literals, no copied code) but **not reviewed by a human**.
  Blind-solver scores of 0.0 on tasks 4 and 6 may mean a hard task or an under-specified instruction.
- Mutation kill ratio is 0.5 to 0.75 on tasks 1, 2 and 7 (threshold 0.5): their tests are weaker than the others.
- Eight tasks from one repo (the challenge asks for five or more). The LLM is nondeterministic: a rerun makes
  different features. Resume uses `attempts.jsonl` and the accepted set.
- Task 6 (terminal spinner) depends on terminal behaviour mocked in tests; we ran the suite twice for flakiness only.
