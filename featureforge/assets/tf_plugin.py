"""pytest plugin: write {nodeid: passed|failed|skipped|error} to $TF_OUT."""
import json
import os

_res = {}


def pytest_runtest_logreport(report):
    nid = report.nodeid
    if report.when == "setup" and report.outcome in ("failed",):
        _res[nid] = "error"
    elif report.when == "setup" and report.skipped:
        _res[nid] = "skipped"
    elif report.when == "call":
        _res[nid] = report.outcome  # passed / failed / skipped
        if getattr(report, "wasxfail", None):
            _res[nid] = "skipped"
    elif report.when == "teardown" and report.outcome == "failed" and _res.get(nid) == "passed":
        _res[nid] = "error"


def pytest_sessionfinish(session):
    path = os.environ.get("TF_OUT")
    if path:
        with open(path, "w") as f:
            json.dump(_res, f)
