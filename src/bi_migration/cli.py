from __future__ import annotations
import argparse, json
from .config import Config
from .pipeline import run
from .parity import compare_metrics, synthetic_parity
from .inventory import generate

def main(argv=None):
    p = argparse.ArgumentParser(prog="bi-migration")
    sub = p.add_subparsers(dest="cmd", required=True)
    sub.add_parser("plan")
    pv = sub.add_parser("parity"); pv.add_argument("--drift", action="store_true")
    args = p.parse_args(argv)
    cfg = Config()
    if args.cmd == "plan":
        out = run(cfg)
        print(json.dumps(out["report"], indent=2))
        return 0
    if args.cmd == "parity":
        row = generate()[0]
        legacy, rebuilt = synthetic_parity(row, seed_offset=1 if args.drift else 0)
        result = compare_metrics(legacy, rebuilt, cfg)
        print(json.dumps(result, indent=2))
        return 0 if result["status"] != "fail" else 1
    return 2
