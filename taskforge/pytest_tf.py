"""pytest plugin used by TaskForge.

Reports per-test outcomes as JSON and, on request, collects per-test line coverage
(coverage contexts) and call traces (arguments and return values) for chosen functions.
Controlled through environment variables so it never changes the code under test.
"""
import json
import os
import sys

_out = {}
_state = {"cov": None, "trace": None, "records": {}}


def _short(rep):
    try:
        text = rep.longreprtext
    except Exception:
        return ""
    lines = [l for l in text.strip().splitlines() if l.strip()]
    tail = [l for l in lines if l.startswith("E ")]
    pick = tail[:4] if tail else lines[-3:]
    return " | ".join(s.strip() for s in pick)[:400]


def pytest_sessionstart(session):
    if os.environ.get("TF_COV"):
        import coverage
        roots = [p for p in os.environ["TF_COV"].split(os.pathsep) if p]
        _state["cov"] = coverage.Coverage(data_file=None, source=roots, branch=False)
        _state["cov"].start()
    spec = os.environ.get("TF_TRACE")
    if spec:
        with open(spec) as fh:
            targets = json.load(fh)
        _state["trace"] = {(t["file"], t["firstlineno"]): t for t in targets}
        for t in targets:
            _state["records"].setdefault(t["key"], [])


def pytest_runtest_setup(item):
    if _state["cov"] is not None:
        _state["cov"].switch_context(item.nodeid)


def _profile(frame, event, arg):
    trace = _state["trace"]
    code = frame.f_code
    key = (code.co_filename, code.co_firstlineno)
    t = trace.get(key)
    if t is None:
        return
    rec = _state["records"][t["key"]]
    if event == "call":
        if len(rec) >= 400:
            return
        names = code.co_varnames[: code.co_argcount]
        try:
            args = [repr(frame.f_locals[n]) for n in names]
        except Exception:
            args = None
        frame.f_locals  # noqa
        stack = _state.setdefault("stack", [])
        stack.append({"args": args, "names": list(names), "ret": None, "frame": id(frame)})
    elif event == "return":
        stack = _state.get("stack") or []
        if stack and stack[-1]["frame"] == id(frame):
            item = stack.pop()
            try:
                item["ret"] = repr(arg)
            except Exception:
                item["ret"] = None
            item["exc"] = False
            item.pop("frame", None)
            rec.append(item)


def pytest_runtest_call(item):
    if _state["trace"] is not None:
        sys.setprofile(_profile)


def pytest_runtest_teardown(item):
    if _state["trace"] is not None:
        sys.setprofile(None)
        _state["stack"] = []


def pytest_runtest_logreport(report):
    if report.when == "call":
        if report.passed:
            _out[report.nodeid] = ["passed", ""]
        elif report.failed:
            _out[report.nodeid] = ["failed", _short(report)]
        else:
            _out[report.nodeid] = ["skipped", ""]
    elif report.when == "setup":
        if report.failed:
            _out[report.nodeid] = ["error", _short(report)]
        elif report.skipped:
            _out[report.nodeid] = ["skipped", ""]


def pytest_sessionfinish(session, exitstatus):
    result = {"outcomes": _out, "exitstatus": int(exitstatus)}
    cov = _state["cov"]
    if cov is not None:
        cov.stop()
        data = cov.get_data()
        files = {}
        for fn in data.measured_files():
            by_line = data.contexts_by_lineno(fn)
            files[fn] = {str(k): sorted(c for c in v if c) for k, v in by_line.items()}
        result["coverage"] = files
    if _state["trace"] is not None:
        result["trace"] = _state["records"]
    path = os.environ.get("TF_OUT")
    if path:
        with open(path, "w") as fh:
            json.dump(result, fh)
