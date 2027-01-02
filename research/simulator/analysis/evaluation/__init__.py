"""Freeze the A-only model, replay independent inputs and score the B holdout."""
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
from statistics import fmean, median, stdev
import subprocess

from analysis.inventory import sha256
from analysis.measurements import CONDITIONS, SETTINGS
from analysis.storage import output

ROOT = Path(__file__).resolve().parents[2]
SIM = ROOT / "simulator/target/release" / ("timing-sim.exe" if os.name == "nt" else "timing-sim")
RULES = dict(minimum=5, frames=2, air_ms=33, segment_fraction=0.03)
ENDPOINTS = [("rest", "segment_ms"), ("cruise", "segment_ms"),
             ("standing_jump", "air_ms"), ("running_jump", "air_ms"),
             ("running_jump", "segment_ms")]


def read_lines(data):
    rows = {}
    for line in data.splitlines():
        row = json.loads(line)
        key = row["id"]
        if key in rows:
            raise ValueError("Duplicate trial ID")
        rows[key] = row
    return rows


def session(folder, name):
    meta = json.loads((folder / "session.json").read_bytes())
    if meta["session"] != name or meta["source"] not in ("window", "synthetic"):
        raise ValueError("Unexpected session or source")
    if meta["reviewed"] is not True or not all(meta["settings"].get(k) for k in SETTINGS):
        raise ValueError("Review the extracted events and conditions first")
    if meta["recording"] != sha256(folder / "session.mkv"):
        raise ValueError("Recording changed")
    trials = read_lines((folder / "inputs.jsonl").read_bytes())
    obs = read_lines((folder / "observations.jsonl").read_bytes())
    if trials.keys() != obs.keys():
        raise ValueError("Unmatched observations")
    groups = {c: [] for c in CONDITIONS}
    for key, trial in trials.items():
        c = trial["condition"]
        row = obs[key]
        fields = {"id", "condition"}
        if c == "running_jump":
            fields.add("jump_at_ms")
            if not 0 <= trial["jump_at_ms"] <= row["segment_ms"] - row["air_ms"] + 1e-6:
                raise ValueError("Jump outside observed traversal")
        if set(trial) != fields or c not in groups:
            raise ValueError("Unexpected trial input")
        if not 0 < row["frame_ms"] <= 34:
            raise ValueError("Unreliable timing")
        jumps = int(c.endswith("jump"))
        if (row["takeoffs"], row["landings"]) != (jumps, jumps):
            raise ValueError("Invalid observed event count")
        for group, metric in ENDPOINTS:
            if c == group and not (0 < row[metric] <= 60000):
                raise ValueError("Invalid duration")
        groups[c].append(row)
    return meta, groups


def fingerprint(data):
    return hashlib.sha256(json.dumps(data, sort_keys=True, allow_nan=False).encode()).hexdigest()


def freeze(folder):
    folder = output(folder)
    meta, groups = session(folder, "A")
    if any(len(rows) < RULES["minimum"] for rows in groups.values()):
        raise ValueError("Calibration needs five accepted trials per condition")
    # Leave running jumps out of parameter fitting to test both transfer hypotheses.
    model = dict(cruise_ms=median(r["segment_ms"] for r in groups["cruise"]),
                 rest_ms=median(r["segment_ms"] for r in groups["rest"]),
                 air_ms=median(r["air_ms"] for r in groups["standing_jump"]))
    if model["rest_ms"] < model["cruise_ms"] or min(model.values()) < 10:
        raise ValueError("Calibration violates the model assumptions")
    destination = output(folder / "model.json")
    if (folder / "frozen.json").exists():
        raise FileExistsError("Calibration already frozen")
    destination.write_text(json.dumps(model, indent=2), encoding="utf-8")
    snapshot = dict(meta=meta, rules=RULES, model=sha256(destination), simulator=sha256(SIM),
                    at=datetime.now(timezone.utc).isoformat(),
                    inputs=sha256(folder / "inputs.jsonl"),
                    observations=sha256(folder / "observations.jsonl"))
    with (folder / "frozen.json").open("x", encoding="utf-8") as f:
        json.dump(snapshot, f, indent=2)
    return model


def score(groups, predictions):
    if {r["id"] for rows in groups.values() for r in rows} != predictions.keys():
        raise ValueError("Prediction coverage mismatch")
    metrics = []
    for condition, metric in ENDPOINTS:
        rows = groups[condition]
        result = dict(condition=condition, metric=metric, n=len(rows), status="unverified")
        metrics.append(result)
        if not rows:
            continue
        values = [r[metric] for r in rows]
        simulated = [predictions[r["id"]] for r in rows]
        events = all(p["condition"] == condition and p["takeoffs"] == r["takeoffs"]
                     and p["landings"] == r["landings"] for p, r in zip(simulated, rows))
        errors = [abs(p[metric]-v) for p, v in zip(simulated, values)]
        mean = fmean(values)
        tolerance = max(RULES["frames"] * median(r["frame_ms"] for r in rows),
                        RULES["air_ms"] if metric == "air_ms" else RULES["segment_fraction"] * mean)
        result.update(observed=mean, predicted=fmean(p[metric] for p in simulated),
                      sd=stdev(values) if len(rows)>1 else None,
                      mae=fmean(errors), maximum=max(errors), limit=tolerance, events=events)
        if len(rows) >= RULES["minimum"]:
            result["status"] = "pass" if events and result["mae"] <= tolerance else "fail"
    return metrics


def compare(calibration, holdout):
    holdout = output(holdout)
    snapshot = json.loads((calibration / "frozen.json").read_bytes())
    model = calibration / "model.json"
    if (snapshot["rules"] != RULES or snapshot["simulator"] != sha256(SIM)
            or snapshot["model"] != sha256(model)
            or snapshot["inputs"] != sha256(calibration / "inputs.jsonl")
            or snapshot["observations"] != sha256(calibration / "observations.jsonl")):
        raise ValueError("Frozen calibration changed")
    a = snapshot["meta"]
    b, groups = session(holdout, "B")
    for key in ("source", "build", "settings", "detectors"):
        if a[key] != b[key]:
            raise ValueError(f"Session mismatch in {key}")
    if a["recording"] == b["recording"]:
        raise ValueError("A and B must be distinct recordings")
    if datetime.fromisoformat(b["started"]) <= datetime.fromisoformat(snapshot["at"]):
        raise ValueError("Capture B after freezing A")
    # The executable receives only the frozen model and the action/state inputs.
    cmd = [SIM, "replay", model, holdout / "inputs.jsonl"]
    raw = subprocess.check_output(cmd) if any(groups.values()) else b""
    if raw and raw != subprocess.check_output(cmd):
        raise ValueError("Replay is not deterministic")
    predictions = read_lines(raw)
    metrics = score(groups, predictions)
    output(holdout / "predictions.jsonl").write_bytes(raw)
    statuses = {m["status"] for m in metrics}
    status = "fail" if "fail" in statuses else "unverified" if "unverified" in statuses else "pass"
    summary = dict(source=b["source"], build=b["build"], status=status, metrics=metrics,
                   excluded=b["excluded"], calibration=fingerprint(snapshot), rules=RULES,
                   holdout=fingerprint([b, sha256(holdout / "inputs.jsonl"),
                                         sha256(holdout / "observations.jsonl")]))
    output(holdout / "summary.json").write_text(
        json.dumps(summary, indent=2, allow_nan=False), encoding="utf-8")
    return summary
