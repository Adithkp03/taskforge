# FeatureForge (TaskForge v2): Coding Task Factory for pallets/click

Team Vanquishers: Adith K P, Pradyodh P Nambiar, Akash Rajeev, Abindas P.
Innodata AI Hackathon, Challenge 1 (Coding Task Factory).

FeatureForge turns a pinned open-source repo into Harbor-format **new-feature** coding tasks.
An LLM designs a feature and writes a reference implementation plus hidden tests. Deterministic
gates then decide whether the task is accepted. Nothing reaches `out_click/` unless every gate passes.

- Target repo: `pallets/click` 8.5.1, `base_commit = cf19179e8e2fd54c601378cec9e0d21bb12b6fb1` (unmodified; the baseline suite is green before any task is made).
- Output: 6 Harbor 0.25 task packages in `out_click/click-feat-01..06-*`.
- Local replay of the Harbor contract: every task scores **nop 0.0** and **oracle 1.0** (`evidence/replay_validation.txt`).
- `harbor lint` (harbor 0.25.0): clean except one shared-verifier warning (`evidence/harbor_lint.txt`).
- Model use is declared in `docs/TECHNICAL.md` (Gemini free tier only, no billing).

## Task package layout (Harbor 0.25)

```
out_click/click-feat-NN-slug/
  instruction.md            what the agent sees (feature spec, no implementation)
  task.toml                 schema 1.4, 40-char base_commit, repository, authors
  environment/Dockerfile    python:3.12-slim, clones click, checks out base_commit, asserts the hash
  solution/solve.sh         oracle: git apply solution.patch
  solution/solution.patch   reference implementation (src/click only)
  tests/test.sh             copies hidden tests into the repo, runs the full suite, writes reward.txt
  tests/test_tf_<slug>.py   hidden feature tests
  tests/fail_to_pass.json   new tests that fail on base_commit and pass with the patch
  tests/pass_to_pass.json   existing tests that must keep passing
  tests/grade.py, tf_plugin.py   reward = 1.0 only if all fail_to_pass pass and no pass_to_pass breaks
  task_meta.json            spec, mutation stats, validation record
```

## Validate (for judges)

Docker, official Harbor:
```
python3.12 -m venv .venv && . .venv/bin/activate
pip install 'harbor==0.25.*'
scripts/run_validation.sh out_click      # lint, then harbor run -a nop and -a oracle per task
```
No Docker (same test.sh and solve.sh, run on a fresh checkout of base_commit):
```
git clone https://github.com/pallets/click && pip install -e click pytest==8.4.1
PY=$(which python) scripts/replay_validation.sh out_click click
```

## Regenerate

```
export GEMINI_API_KEY=...   # free-tier key
python -m featureforge generate --n 6 --seed 1 --out out_click --work /tmp/ffwork
python -m featureforge emulate --out out_click     # nop/oracle replay
python -m featureforge blind --out out_click       # blind-solver difficulty check
```
Generation is resumable (`attempts.jsonl` records every attempt with its reject reason).

## Layout

- `featureforge/` pipeline (propose, implement, validate, instruction, export)
- `out_click/` accepted tasks, `attempts.jsonl` (all 77 attempts), `validation_matrix.json`, `blind_solver.json`
- `scripts/` judge scripts; `evidence/` captured outputs; `docs/TECHNICAL.md` design, models, limits
- `legacy/` earlier TaskForge v1 (bugfix tasks on mutated repos). Not part of this submission.

Honest limits are in `docs/TECHNICAL.md`, section "Limits".
