# TaskForge: a Coding Task Factory

Team **Vanquishers** (Adith K P, Pradyodh P Nambiar, Akash Rajeev, Abindas P). Innodata AI Hackathon, Challenge 1.

TaskForge turns real open-source Python repositories into **verified, varied, reproducible coding tasks** for evaluating coding agents. It needs no LLM and no network at run time. Every task is checked by actually running code, not by trusting a model.

## What it produces

Each task (`tasks/<id>/`) holds:

| file | purpose |
|---|---|
| `statement.md` | what the solver sees: symptom or spec, failing tests, acceptance criteria |
| `unsolved.patch` | applied to the seed repo to create the broken or stubbed state |
| `reference.patch` | the known-good solution (reverses `unsolved.patch`) |
| `hidden/test_tf_generated.py` | extra differential tests generated from the correct code, never shown to the solver |
| `task.json` | metadata, difficulty, operators used, answer key |
| `validation.json` | result of every validation check |

Two task types: **bugfix** (a seeded defect, 1 to k edits) and **implement** (a function body removed, solver rewrites it from its docstring and tests).

Seeds (vendored, trimmed sdists): cachetools 7.3.6 (MIT), toolz 1.2.0 (BSD-3), tabulate 0.10.0 (MIT).

## Quick start

```
python -m venv .venv && . .venv/bin/activate
pip install -r requirements.txt
python -m taskforge generate --seed 42 --per-repo 24 --out out     # resumable, deterministic
python -m taskforge validate --out out                             # resumable
python -m taskforge evaluate --out out --solver oracle             # also: null, search, llm
python -m taskforge report   --out out                             # out/report/index.html
python -m pytest tests -q
```
`--budget SECONDS` on generate, validate and evaluate stops early; re-run to resume. Docker: `docker build -t taskforge . && docker run taskforge --help`.

The optional `llm` solver uses Gemini if `GEMINI_API_KEY` is set (free tier is enough). Nothing else depends on it.

## Sample outputs and evidence

`sample_out/` is the complete run for seed 42: 62 tasks, `results/*.json`, `report/index.html` (open it in a browser), `report/metrics.json`, `repro.json`.

| measure | result |
|---|---|
| tasks generated / accepted / rejected | 62 / 61 / 1 (rejected: statement leaked the fix) |
| mean mutant kill ratio of the test suite per task | 0.926 (gate 0.4) |
| oracle solver (reference patch) | 61 / 61 resolved |
| null solver (changes nothing) | 0 / 61 |
| search solver (non-LLM spectrum fault localisation + edit search) | 24 / 61 (24 / 38 bugfix, 0 / 23 implement) |
| reproducibility | two independent `--fresh` runs give identical `content_sha256` |
| variation | 8 mutation operators, 38 distinct functions in 9 files, 61 distinct patches, 20 easy / 27 medium / 14 hard |

The gap between oracle (61), search (24) and null (0) shows tasks are solvable, not trivial, and not passable by doing nothing.

## Layout

```
taskforge/   mutate.py analyze.py gentests.py stmt.py generate.py validate.py solvers.py evaluate.py report.py seeds.py pytest_tf.py cli.py
seeds/       vendored seed repositories
tests/       unit tests for the factory itself, including negative tests for the validator
docs/TECHNICAL.md   design and validation write-up
```

Licence notes: seed repositories keep their own licences (see each folder).
