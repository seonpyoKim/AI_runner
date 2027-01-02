"""Read the existing archive offline and print aggregates only."""
import argparse
import json

from analysis.inventory import recordings
from analysis.replay import archive, events, save, structure, timing


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    stages = {"structure": structure.analyze, "timing": timing.analyze, "events": events.analyze}
    parser.add_argument("stage", choices=stages)
    args = parser.parse_args()
    samples = archive(recordings())
    rows, summary = stages[args.stage](samples)
    save(samples, args.stage, rows)
    print(json.dumps(summary, indent=2))
    if any(r["status"] == "unresolved" for r in rows):
        raise SystemExit("Some files could not be parsed. Review the private report.")


if __name__ == "__main__":
    main()
