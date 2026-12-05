#!/bin/bash
# Copies the hidden feature tests into the repository and runs the whole suite,
# then writes /logs/verifier/reward.txt (see grade.py for the reward rule).
APP_DIR="${APP_DIR:-/app}"; TESTS_DIR="${TESTS_DIR:-/tests}"; LOG_DIR="${LOG_DIR:-/logs/verifier}"; PY="${PY:-python}"
mkdir -p "$LOG_DIR"
cp "$TESTS_DIR"/test_tf_*.py "$APP_DIR/tests/"
cd "$APP_DIR"
PYTHONPATH="$TESTS_DIR${EXTRA_PYTHONPATH:+:$EXTRA_PYTHONPATH}" TF_OUT="$LOG_DIR/outcomes.json" "$PY" -m pytest -p tf_plugin -p no:cacheprovider -q --continue-on-collection-errors tests > "$LOG_DIR/pytest.log" 2>&1
TESTS_DIR="$TESTS_DIR" LOG_DIR="$LOG_DIR" TF_OUT="$LOG_DIR/outcomes.json" "$PY" "$TESTS_DIR/grade.py"
