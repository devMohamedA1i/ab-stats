"""CLI for data-ab-stats."""

from __future__ import annotations

import argparse
import json
import sys

from . import __version__
from .core import analyse_ab, required_sample_size


def build_parser():
    p = argparse.ArgumentParser(prog="data-ab-stats", description="Analyse A/B tests.")
    sub = p.add_subparsers(dest="command", required=True)
    test = sub.add_parser("test", help="analyse an experiment")
    test.add_argument("--a-conv", type=int, required=True)
    test.add_argument("--a-n", type=int, required=True)
    test.add_argument("--b-conv", type=int, required=True)
    test.add_argument("--b-n", type=int, required=True)
    test.add_argument("--json", action="store_true")
    size = sub.add_parser("sample-size", help="required n per group")
    size.add_argument("--baseline", type=float, required=True)
    size.add_argument("--mde", type=float, required=True)
    size.add_argument("--power", type=float, default=0.8)
    size.add_argument("--json", action="store_true")
    p.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    return p


def main(argv=None):
    args = build_parser().parse_args(argv)
    try:
        if args.command == "sample-size":
            result = required_sample_size(args.baseline, args.mde, power=args.power)
            print(json.dumps(result, indent=2) if args.json else f"per_group={result['per_group']}")
            return 0
        result = analyse_ab(args.a_conv, args.a_n, args.b_conv, args.b_n)
        if args.json:
            print(json.dumps(result, indent=2))
        else:
            freq = result["frequentist"]
            print(
                f"rates a={result['rates']['a']} b={result['rates']['b']} "
                f"p={freq['p_value']} prob_b_wins={result['bayesian']['prob_b_wins']} "
                f"srm={result['srm']['srm']}"
            )
        return 0
    except Exception as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
