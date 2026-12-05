#!/bin/bash
# Reference implementation: applies the upstream-style patch to the repository.
set -e
cd "${APP_DIR:-/app}"
git apply "${SOLUTION_DIR:-/solution}/solution.patch"
