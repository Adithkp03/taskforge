"""Seed codebases: loading, isolated workspaces and the pytest runner."""
from __future__ import annotations

import json
import os
import shutil
import signal
import subprocess
import sys
import tempfile
from dataclasses import dataclass, field
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def load_seed_configs() -> dict:
    return json.loads((ROOT / "seeds.json").read_text())


@dataclass
class RunResult:
    outcomes: dict = field(default_factory=dict)  # nodeid -> (outcome, message)
    coverage: dict | None = None
    trace: dict | None = None
    timed_out: bool = False
    returncode: int = 0

    def passed(self):
        return {k for k, v in self.outcomes.items() if v[0] == "passed"}

    def failed(self):
        return {k for k, v in self.outcomes.items() if v[0] in ("failed", "error")}


class Workspace:
    """A throwaway copy of a seed repository in which tests can be run."""

    def __init__(self, name: str, cfg: dict, base: str | None = None):
        self.name, self.cfg = name, cfg
        self.dir = Path(tempfile.mkdtemp(prefix=f"tf_{name}_", dir=base))
        self.src = ROOT / cfg["path"]
        shutil.copytree(self.src, self.dir / "repo", ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))
        self.repo = self.dir / "repo"
        self._touched: set[str] = set()

    # -- file helpers
    def read(self, rel: str) -> str:
        return (self.repo / rel).read_text()

    def write(self, rel: str, text: str):
        (self.repo / rel).write_text(text)
        self._touched.add(rel)

    def reset(self):
        for rel in list(self._touched):
            shutil.copy2(self.src / rel, self.repo / rel)
        self._touched.clear()

    def close(self):
        shutil.rmtree(self.dir, ignore_errors=True)

    def __enter__(self):
        return self

    def __exit__(self, *a):
        self.close()

    # -- running tests
    def run(self, nodeids=None, files=None, cov: bool = False, trace: list | None = None,
            timeout: int = 100, per_test_timeout: int = 8) -> RunResult:
        env = dict(os.environ)
        env["PYTHONDONTWRITEBYTECODE"] = "1"
        env["PYTHONHASHSEED"] = "0"
        pp = [str(self.repo / self.cfg["pythonpath"]), str(ROOT)]
        env["PYTHONPATH"] = os.pathsep.join(pp)
        out = self.dir / "out.json"
        if out.exists():
            out.unlink()
        env["TF_OUT"] = str(out)
        env.pop("TF_COV", None)
        env.pop("TF_TRACE", None)
        if cov:
            env["TF_COV"] = os.pathsep.join(str(self.repo / Path(g).parent) for g in self.cfg["source_globs"])
        if trace:
            tf = self.dir / "trace.json"
            tf.write_text(json.dumps(trace))
            env["TF_TRACE"] = str(tf)
        args = [sys.executable, "-m", "pytest", "-p", "taskforge.pytest_tf", "-p", "no:cacheprovider",
                "-q", "--timeout", str(per_test_timeout), "-o", "addopts=", "--no-header"]
        if nodeids:
            args += list(nodeids)
        elif files:
            args += list(files)
        else:
            args += list(self.cfg["tests"])
        res = RunResult()
        try:
            proc = subprocess.Popen(args, cwd=self.repo, env=env, stdout=subprocess.DEVNULL,
                                    stderr=subprocess.DEVNULL, start_new_session=True)
            try:
                res.returncode = proc.wait(timeout=timeout)
            except subprocess.TimeoutExpired:
                try:
                    os.killpg(proc.pid, signal.SIGKILL)  # kill the whole group, incl. grandchildren
                except ProcessLookupError:
                    pass
                proc.wait()
                res.timed_out = True
                res.returncode = -9
        except OSError:
            res.returncode = -1
        if out.exists():
            data = json.loads(out.read_text())
            res.outcomes = {k: tuple(v) for k, v in data["outcomes"].items()}
            res.coverage = data.get("coverage")
            res.trace = data.get("trace")
        return res
