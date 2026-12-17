"""starfall run <scenario.json> --runs N --seed S --out DIR"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

from . import __version__
from .models import Scenario
from .network import load_network, validate
from .sim import Simulator


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="starfall")
    sub = ap.add_subparsers(dest="cmd", required=True)
    v = sub.add_parser("validate", help="check a network file")
    v.add_argument("network")
    r = sub.add_parser("run", help="run a scenario")
    r.add_argument("scenario")
    r.add_argument("--seed", type=int)
    r.add_argument("--out", default="results")
    args = ap.parse_args(argv)

    if args.cmd == "validate":
        problems = validate(load_network(args.network))
        print("ok" if not problems else "\n".join(problems))
        return 1 if problems else 0

    scn_path = Path(args.scenario)
    scn = Scenario.model_validate(json.loads(scn_path.read_text()))
    net = load_network(scn_path.parent / scn.network)
    state = Simulator(net, scn, args.seed if args.seed is not None else scn.master_seed).run()
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    (out / "result.json").write_text(json.dumps(
        {"engine_version": __version__, "scenario": scn.name, "days": len(state.history)}, indent=2))
    print(f"wrote {out / 'result.json'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
