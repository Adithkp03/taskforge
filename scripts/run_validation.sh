#!/bin/bash
# Judge entry point: official Harbor validation in Docker (nop must score 0.0, oracle 1.0).
# Needs: docker, python>=3.12, `pip install 'harbor==0.25.*'`.
# Usage: scripts/run_validation.sh [tasks_dir=out_click]
set -u
TASKS="${1:-out_click}"; JOBS="${JOBS_DIR:-validation_jobs}"; fail=0
command -v docker >/dev/null || { echo "docker not found; use scripts/replay_validation.sh for the no-Docker replay"; exit 2; }
for t in "$TASKS"/click-feat-*; do
  harbor lint "$t" || true
  for agent in nop oracle; do
    harbor run -p "$t" -a "$agent" -o "$JOBS/$(basename "$t")-$agent" -n 1 || fail=1
  done
done
python3 - "$JOBS" <<'PY'
import json, sys, pathlib
bad = 0
for res in sorted(pathlib.Path(sys.argv[1]).glob("*/*/result.json")):
    job = res.parent.parent.name; want = 0.0 if job.endswith("-nop") else 1.0
    txt = res.read_text(); data = json.loads(txt)
    rewards = []
    def walk(o):
        if isinstance(o, dict):
            for k, v in o.items():
                if k == "reward" and isinstance(v, (int, float)): rewards.append(float(v))
                else: walk(v)
        elif isinstance(o, list):
            for v in o: walk(v)
    walk(data)
    got = rewards[-1] if rewards else None
    ok = got == want; bad += not ok
    print(f"{job:55s} reward={got} expected={want} {'OK' if ok else 'MISMATCH'}")
sys.exit(1 if bad else 0)
PY
exit $((fail))
