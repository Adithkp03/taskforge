"""Harbor reward from outcomes: any regression failure -> 0.0; all feature tests pass -> 1.0;
otherwise the share of passing feature tests."""
import json
import os
import sys

tests_dir = os.environ.get("TESTS_DIR", "/tests")
log_dir = os.environ.get("LOG_DIR", "/logs/verifier")
out = os.environ.get("TF_OUT", os.path.join(log_dir, "outcomes.json"))
try:
    got = json.load(open(out))
except Exception:
    got = {}  # pytest produced nothing (e.g. the solution broke imports): every test counts as failed
reward = None
if True:
    f2p = json.load(open(os.path.join(tests_dir, "fail_to_pass.json")))
    p2p = json.load(open(os.path.join(tests_dir, "pass_to_pass.json")))
    if any(got.get(t) != "passed" for t in p2p):
        reward = 0.0
    else:
        ok = sum(1 for t in f2p if got.get(t) == "passed")
        reward = 1.0 if ok == len(f2p) else round(ok / len(f2p), 4)
    summary = {"reward": reward, "f2p_passed": sum(1 for t in f2p if got.get(t) == "passed"), "f2p_total": len(f2p),
               "p2p_failed": [t for t in p2p if got.get(t) != "passed"][:20]}
    json.dump(summary, open(os.path.join(log_dir, "summary.json"), "w"), indent=1)
open(os.path.join(log_dir, "reward.txt"), "w").write(str(reward))
print("reward", reward)
