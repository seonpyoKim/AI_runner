"""Explore the visible jump cue on short, reviewed stationary recordings (H4)."""
import argparse
from collections import Counter
from datetime import datetime, timezone
from itertools import combinations
import json
from pathlib import Path
from statistics import fmean, median, stdev

from analysis.inventory import sha256
from analysis.measurements import standing, write_lines
from analysis.storage import output, root

TARGETS = ("air_ms", "lift_px")
GROUPS = ("short", "intermediate", "long")
MIN_GROUP = 5


def detect(frame):
    """Locate the bottom of a dark boot in the reviewed 1080p view."""
    row = standing.detect(frame, extra_keys=((287, 145), (302, 145)))
    row["boot"] = None
    for y in range(233, -1, -1):
        start = (y * 320 + 65) * 3
        matches = 0
        for p in range(start, start + 90, 3):
            r, g, b = frame[p:p+3]
            if r < 96 and g < 78 and b < 96 and 4 < r-g < 40 and g-8 < b < r+25:
                matches += 1
                if matches == 2:
                    row["boot"] = y
                    return row
    return row


def single_jump(pts, rows, i):
    # Leave a margin around one cue. The pilot detector still has to confirm
    # a transition from contact to air and two frames of stable contact.
    cut = next((j for j in range(i+6, len(rows)) if not rows[j]["air"]), len(rows)-1)
    if i < 5 or cut+2 >= len(rows):
        raise ValueError("Truncated window")
    interval = slice(i-5, cut+3)
    records = standing.observations(pts[interval], rows[interval])
    if len(records) != 1:
        raise ValueError("Overlapping cues")
    record = records[0]
    if record["hud_off_ms"] >= record["landing_ms"]:
        raise ValueError("Late cue offset")
    boots = [r["boot"] for r in rows[i:cut]]
    if None in boots or min(boots) < 1:
        raise ValueError("Unclear peak")
    record["lift_px"] = 225 - min(boots)
    del record["id"]
    return record


def collect(pts, rows):
    if len(pts) != len(rows) or any(b <= a for a, b in zip(pts, pts[1:])):
        raise ValueError("Invalid frame times")
    valid, excluded = [], []
    for i in range(1, len(rows)):
        if rows[i]["jump"] and not rows[i-1]["jump"]:
            try:
                valid.append(single_jump(pts, rows, i))
            except ValueError as error:
                excluded.append(dict(hud_on_ms=pts[i], reason=str(error)))
    return valid, excluded


def group(record):
    hold = record["hud_duration_ms"]
    if hold < 100:
        return "short"
    return "intermediate" if hold < 300 else "long"


def predict(model, hold):
    if "cuts" in model:
        return model["levels"][sum(hold > edge for edge in model["cuts"])]
    x = min(hold, model["cap"])
    return model["intercept"] + model["slope"] * x


def candidates(pairs):
    """Generate nondecreasing responses on A. Avoid fitting singletons as a band."""
    xs, ys = zip(*sorted(pairs))
    yield "constant", dict(cuts=[], levels=[median(ys)])
    breaks = [i for i in range(2, len(xs)-1) if xs[i-1] < xs[i]]
    for i, j in combinations(breaks, 2):
        if j-i < 2:
            continue
        levels = [median(ys[:i]), median(ys[i:j]), median(ys[j:])]
        if levels == sorted(levels):
            yield "bands", dict(cuts=[(xs[k-1]+xs[k])/2 for k in (i, j)], levels=levels)

    # Try each observed hold as the onset of a plateau. Test rising
    # or flat lines through two samples with distinct capped durations.
    for cap in sorted(set(xs)):
        capped = list(zip((min(x, cap) for x in xs), ys))
        for (left, low), (right, high) in combinations(capped, 2):
            if left == right or high < low:
                continue
            slope = (high-low)/(right-left)
            yield "continuous", dict(cap=cap, slope=slope, intercept=low-left*slope)


def fit(pairs):
    best = {}
    for kind, model in candidates(pairs):
        loss = sum(abs(predict(model, x)-y) for x, y in pairs)
        if kind not in best or loss < best[kind][0]:
            best[kind] = loss, model
    return {kind: m for kind, (_, m) in best.items()}


def calibrate(records):
    counts = Counter(map(group, records))
    if any(counts[g] < MIN_GROUP for g in GROUPS):
        raise ValueError("Need at least five valid jumps per cue group in A")
    models = {key: fit([(r["hud_duration_ms"], r[key]) for r in records]) for key in TARGETS}
    if any(set(model) != {"constant", "bands", "continuous"} for model in models.values()):
        raise ValueError("Cannot fit all three candidate responses")
    return models


def compare(records, models):
    """Positive bias means overprediction. Use identical observations for all models."""
    scores = {}
    for label in ("all", *GROUPS):
        members = [r for r in records if label == "all" or group(r) == label]
        stats = scores[label] = {"n": len(members)}
        if not members:
            continue
        stats["frame_ms"] = median(r["frame_ms"] for r in members)
        for key in TARGETS:
            values = [r[key] for r in members]
            results = stats[key] = dict(mean=fmean(values), median=median(values),
                                        sd=stdev(values) if len(values) > 1 else None,
                                        low=min(values), high=max(values))
            for name, model in models[key].items():
                errors = [predict(model, r["hud_duration_ms"]) - r[key] for r in members]
                results[name] = dict(mae=fmean(map(abs, errors)), bias=fmean(errors),
                                     worst=max(map(abs, errors)))
    return scores


def peak_coverage(records, tolerance):
    """Minimum number of fixed screen positions covering the data within tolerance."""
    # Put each interval as far right as possible while covering the leftmost
    # uncovered value. No other placement can cover more of the remaining values.
    count, end = 0, None
    for peak in sorted(r["lift_px"] for r in records):
        if end is None or peak > end:
            end = peak + 2*tolerance
            count += 1
    return count


def load_capture(directory, phase=None):
    if not directory.is_relative_to(root()):
        raise ValueError("Keep recordings and H4 measurements under storage.root")
    meta = json.loads(output(directory / "capture.json").read_bytes())
    if meta["source"] != "window" or meta["session"] not in ("A", "B"):
        raise ValueError("Expected an A or B window capture")
    if phase is not None and meta["session"] != phase:
        raise ValueError("Unexpected session or recording source")
    if sha256(output(directory / "session.mkv")) != meta["recording"]:
        raise ValueError("Recording fingerprint mismatch")
    return meta


def check_holdout(lock, meta):
    if meta["build"] != lock["build"] or meta["recording"] == lock["recording"]:
        raise ValueError("Holdout must use the same build and fresh footage")
    if datetime.fromisoformat(meta["started"]) <= datetime.fromisoformat(lock["created"]):
        raise ValueError("Record B after freezing A")


def extract(directory, meta):
    video = output(directory / "session.mkv")
    pts, rows = standing.decode(video, 0, 75_000, detector=detect)
    if len(rows) != meta["frames"]:
        raise ValueError("Use a complete recording of at most 75 seconds")
    records, excluded = collect(pts, rows)
    write_lines(directory / "h4-observations.jsonl", records)
    write_lines(directory / "h4-exclusions.jsonl", excluded)
    print(f"{meta['session']} accepted {len(records)}, excluded {len(excluded)}")
    print(dict(Counter(r["reason"] for r in excluded)))
    return records


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("calibration", type=Path)
    parser.add_argument("holdout", type=Path, nargs="?")
    args = parser.parse_args()
    a = output(args.calibration)
    meta = load_capture(a, "A")
    path = output(a / "h4-frozen.json")
    if args.holdout is None:
        models = calibrate(extract(a, meta))
        lock = dict(created=datetime.now(timezone.utc).isoformat(), build=meta["build"],
                    recording=meta["recording"], models=models)
        with path.open("x", encoding="utf-8") as stream:
            json.dump(lock, stream, indent=2)
        print("Frozen. Capture B with the same controls and camera.")
        return

    lock = json.loads(path.read_bytes())
    if lock["recording"] != meta["recording"] or lock["build"] != meta["build"]:
        raise ValueError("Calibration changed")
    b = output(args.holdout)
    holdout = load_capture(b, "B")
    check_holdout(lock, holdout)
    if calibrate(extract(a, meta)) != lock["models"]:
        raise ValueError("Cannot reproduce frozen models")
    records = extract(b, holdout)
    scores = compare(records, lock["models"])
    summary = dict(scores=scores, complete=all(scores[g]["n"] >= MIN_GROUP for g in GROUPS),
                   peak_coverage={str(px): peak_coverage(records, px) for px in (3, 4, 5)})
    output(b / "h4-summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(json.dumps(summary, indent=2))
    if not summary["complete"]:
        raise SystemExit("Incomplete comparison. Need five valid jumps per cue group in B.")


if __name__ == "__main__":
    main()
