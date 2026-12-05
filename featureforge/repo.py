"""Pinned target repository: clone, verify commit, baseline run, inventory."""
from __future__ import annotations

import ast
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

REPO_URL = "https://github.com/pallets/click.git"
BASE_REF = "8.5.1"  # release tag; the 40-char hash below is what is recorded and enforced
BASE_COMMIT = "cf19179e8e2fd54c601378cec9e0d21bb12b6fb1"
LICENSE = "BSD-3-Clause"
HERE = Path(__file__).resolve().parent
PLUGIN_DIR = HERE / "assets"


def sh(args, cwd=None, check=True, timeout=300, env=None):
    p = subprocess.run(args, cwd=cwd, capture_output=True, text=True, timeout=timeout, env=env)
    if check and p.returncode:
        raise RuntimeError(f"{args} failed: {p.stderr[-500:]}")
    return p


def ensure_clone(cache: Path, commit: str = BASE_COMMIT) -> Path:
    """Local clone checked out at the recorded commit; refuses a mismatching hash."""
    assert re.fullmatch(r"[0-9a-f]{40}", commit), "base_commit must be a full 40-char hash"
    if not (cache / ".git").exists():
        sh(["git", "clone", "-q", REPO_URL, str(cache)], timeout=600)
    sh(["git", "checkout", "-q", "-f", commit], cwd=cache)
    sh(["git", "clean", "-fdxq"], cwd=cache)
    head = sh(["git", "rev-parse", "HEAD"], cwd=cache).stdout.strip()
    if head != commit:
        raise RuntimeError(f"checkout mismatch {head} != {commit}")
    return cache


def worktree(cache: Path, dest: Path, commit: str = BASE_COMMIT) -> Path:
    if dest.exists():
        shutil.rmtree(dest)
    sh(["git", "worktree", "prune"], cwd=cache, check=False)
    sh(["git", "worktree", "add", "-q", "--detach", "-f", str(dest), commit], cwd=cache)
    return dest


def run_pytest(repo: Path, py: str, targets=None, timeout=240, extra=None) -> dict:
    """Run pytest with the outcome plugin; returns {nodeid: outcome} plus meta."""
    out = repo / ".tf_outcomes.json"
    if out.exists():
        out.unlink()
    env = dict(os.environ, PYTHONPATH=os.pathsep.join([str(repo / "src"), str(PLUGIN_DIR)]), TF_OUT=str(out), PYTHONHASHSEED="0",
               PYTHONDONTWRITEBYTECODE="1")
    args = [py, "-m", "pytest", "-p", "tf_plugin", "-p", "no:cacheprovider", "-q", "-x" if False else "-q"]
    args += list(extra or []) + list(targets or ["tests"])
    try:
        p = subprocess.Popen(args, cwd=repo, env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                             text=True, start_new_session=True)
        try:
            log, _ = p.communicate(timeout=timeout)
            timed_out = False
        except subprocess.TimeoutExpired:
            os.killpg(p.pid, 9)
            log, _ = p.communicate()
            timed_out = True
    except OSError as e:
        return {"outcomes": {}, "log": str(e), "timed_out": False, "rc": -1}
    outcomes = json.loads(out.read_text()) if out.exists() else {}
    return {"outcomes": outcomes, "log": log[-4000:], "timed_out": timed_out, "rc": p.returncode}


def inventory(repo: Path) -> dict:
    """Module -> public functions/classes with signature and first docstring line."""
    inv = {}
    for f in sorted((repo / "src" / "click").glob("*.py")):
        tree = ast.parse(f.read_text())
        items = []
        for n in tree.body:
            if isinstance(n, (ast.FunctionDef, ast.ClassDef)) and not n.name.startswith("_"):
                doc = (ast.get_docstring(n) or "").strip().splitlines()[:1]
                items.append({"name": n.name, "kind": "class" if isinstance(n, ast.ClassDef) else "def",
                              "line": n.lineno, "doc": doc[0] if doc else ""})
        inv[f"src/click/{f.name}"] = {"lines": len(f.read_text().splitlines()), "public": items}
    return inv
