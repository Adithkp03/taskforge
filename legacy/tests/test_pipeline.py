import json
from pathlib import Path
import pytest

OUT = Path(__file__).resolve().parent.parent / "sample_out"


@pytest.mark.skipif(not OUT.exists(), reason="no sample_out")
def test_sample_tasks_complete():
    for t in (OUT / "tasks").iterdir():
        for f in ("task.json", "statement.md", "unsolved.patch", "reference.patch", "validation.json"):
            assert (t / f).exists(), (t, f)
        v = json.loads((t / "validation.json").read_text())
        if v["status"] == "accepted":
            assert v["f2p"], "accepted task needs fail-to-pass tests"
