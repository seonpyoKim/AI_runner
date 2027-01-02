import argparse
from pathlib import Path

from analysis.evaluation import freeze, compare
from analysis.evaluation.report import save

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Freeze A, then compare B against the frozen model")
    actions = parser.add_subparsers(required=True, dest="action")
    actions.add_parser("freeze").add_argument("a", type=Path)
    verify = actions.add_parser("compare")
    verify.add_argument("a", type=Path)
    verify.add_argument("b", type=Path)
    args = parser.parse_args()
    if args.action == "freeze":
        print(freeze(args.a))
    else:
        result = compare(args.a, args.b)
        save(args.b, result)
        if result["status"] != "pass":
            raise SystemExit(1)
