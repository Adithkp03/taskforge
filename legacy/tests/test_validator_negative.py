"""The validator must reject broken tasks, not just accept good ones."""
import json
import shutil
from pathlib import Path

import pytest

from taskforge.validate import validate_all

SRC = Path(__file__).resolve().parent.parent / "sample_out" / "tasks"
TASK = "tf-toolz-bug-3674fc50"


@pytest.fixture
def tmp_task(tmp_path):
    if not (SRC / TASK).exists():
        pytest.skip("sample task missing")
    d = tmp_path / "tasks" / TASK
    shutil.copytree(SRC / TASK, d)
    (d / "validation.json").unlink(missing_ok=True)
    return tmp_path, d


def _run(root):
    validate_all(root, verbose=False)
    return json.loads((root / "tasks" / TASK / "validation.json").read_text())


def test_no_bug_means_no_fail_to_pass(tmp_task):
    root, d = tmp_task
    (d / "unsolved.patch").write_text("")  # nothing is broken
    r = _run(root)
    assert r["status"] == "rejected" and "no_fail_to_pass" in r["reasons"]


def test_statement_leaking_the_fix_is_rejected(tmp_task):
    root, d = tmp_task
    ref = (d / "reference.patch").read_text()
    (d / "statement.md").write_text((d / "statement.md").read_text() + "\n" + ref)
    r = _run(root)
    assert r["status"] == "rejected"
