#!/bin/bash
# Local (no Docker) replay of the Harbor nop/oracle contract for every task in a directory.
# For each task: fresh checkout of base_commit, run tests/test.sh (nop, expect 0.0),
# apply solution/solve.sh, run tests/test.sh again (oracle, expect 1.0).
# Usage: scripts/replay_validation.sh out_click [click_clone_dir]
set -u
OUT="$(cd "${1:-out_click}" && pwd)"; CLONE="${2:-$PWD/click}"; PY="${PY:-python}"
WORK="$(mktemp -d)"; fail=0
printf '%-40s %-8s %-8s\n' task nop oracle
for t in "$OUT"/click-feat-*; do
  name=$(basename "$t"); base=$(grep '^base_commit' "$t/task.toml" | cut -d'"' -f2)
  [ ${#base} -eq 40 ] || { echo "$name: bad base_commit"; fail=1; continue; }
  res=()
  for mode in nop oracle; do
    app="$WORK/$name-$mode"; rm -rf "$app"; git clone -q "$CLONE" "$app" 2>/dev/null && git -c advice.detachedHead=false -C "$app" checkout -q "$base" 2>/dev/null
    logs="$WORK/$name-$mode-logs"; mkdir -p "$logs"
    [ $mode = oracle ] && APP_DIR="$app" SOLUTION_DIR="$t/solution" bash "$t/solution/solve.sh" >/dev/null 2>&1
    APP_DIR="$app" TESTS_DIR="$t/tests" LOG_DIR="$logs" PY="$PY" EXTRA_PYTHONPATH="$app/src" bash "$t/tests/test.sh" >/dev/null 2>&1
    res+=("$(cat "$logs/reward.txt" 2>/dev/null || echo ERR)")
  done
  ok=OK; [ "${res[0]}" = "0.0" ] && [ "${res[1]}" = "1.0" ] || { ok=FAIL; fail=1; }
  printf '%-40s %-8s %-8s %s\n' "$name" "${res[0]}" "${res[1]}" "$ok"
done
rm -rf "$WORK"; exit $fail
