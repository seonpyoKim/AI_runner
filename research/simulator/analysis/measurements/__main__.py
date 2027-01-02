import argparse
import json
from pathlib import Path

from analysis.measurements import extract

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Measure local trial windows using presentation times")
    parser.add_argument("session", type=Path)
    parser.add_argument("protocol", type=Path)
    args = parser.parse_args()
    kept, excluded = extract(args.session, json.loads(args.protocol.read_bytes()))
    print(f"Extracted {kept} trials, excluded {excluded}. Review observations before scoring.")
