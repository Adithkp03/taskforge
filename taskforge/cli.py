import argparse
import json
from pathlib import Path

from .seeds import load_seed_configs


def main(argv=None):
    p = argparse.ArgumentParser(prog="taskforge", description="Coding Task Factory")
    sub = p.add_subparsers(dest="cmd", required=True)
    g = sub.add_parser("generate", help="generate tasks from seed repositories")
    g.add_argument("--seed", type=int, default=42)
    g.add_argument("--per-repo", type=int, default=24)
    g.add_argument("--repos", nargs="*", default=None)
    g.add_argument("--out", default="out")
    g.add_argument("--budget", type=float, default=None, help="stop after N seconds; re-run to resume")
    g.add_argument("--fresh", action="store_true")
    v = sub.add_parser("validate", help="validate generated tasks")
    v.add_argument("--out", default="out")
    v.add_argument("--only", nargs="*", default=None)
    v.add_argument("--budget", type=float, default=None)
    v.add_argument("--redo", action="store_true")
    e = sub.add_parser("evaluate", help="score a solver on validated tasks")
    e.add_argument("--out", default="out")
    e.add_argument("--solver", default="oracle", choices=["oracle", "null", "search", "llm"])
    e.add_argument("--budget", type=float, default=None)
    e.add_argument("--redo", action="store_true")
    r = sub.add_parser("report", help="build the HTML/JSON evidence report")
    r.add_argument("--out", default="out")
    a = p.parse_args(argv)
    if a.cmd == "generate":
        from .generate import generate_all
        repos = a.repos or list(load_seed_configs())
        m = generate_all(repos, a.seed, Path(a.out), a.per_repo, budget=a.budget, fresh=a.fresh)
        print(json.dumps({k: m.get(k) for k in ("complete", "seed", "count", "content_sha256")}, indent=2))
    elif a.cmd == "validate":
        from .validate import validate_all
        print(json.dumps(validate_all(Path(a.out), only=set(a.only) if a.only else None, budget=a.budget, redo=a.redo), indent=2))
    elif a.cmd == "evaluate":
        from .evaluate import evaluate_all
        print(json.dumps(evaluate_all(Path(a.out), a.solver, a.budget, a.redo), indent=2))
    elif a.cmd == "report":
        from .report import build
        print(json.dumps(build(Path(a.out)), indent=2))
