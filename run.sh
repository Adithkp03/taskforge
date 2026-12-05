#!/bin/bash
cd "$(dirname "$0")" && . .venv/bin/activate
export GEMINI_API_KEY="$(cat ${GEMINI_KEY_FILE:-/dev/null})" FF_PYTHON=$PWD/.venv/bin/python FF_MODELS=gemini-3.5-flash-lite,gemini-flash-lite-latest,gemini-3.1-flash-lite
timeout 112 python -m featureforge generate --n ${N:-6} --seed ${SEED:-1} --out out_click --work /tmp/ffwork --budget ${B:-85} "$@" 2>&1 | grep -v "llm ok" | tail -${T:-14}
