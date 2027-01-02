"""Extract event edges from a fixed camera using small luminance regions."""
import json
import math
import statistics
import subprocess

from analysis.capture import timestamps
from analysis.inventory import sha256
from analysis.storage import output

WIDTH, HEIGHT = 320, 180
CONDITIONS = ("rest", "cruise", "standing_jump", "running_jump")
SETTINGS = ("character", "equipment", "stats", "camera", "graphics", "route", "bindings")


def region(rule):
    x, y, w, h = rule["box"]
    if not (0 <= x < x+w <= WIDTH and 0 <= y < y+h <= HEIGHT):
        raise ValueError("Detector box exceeds 320x180")
    if ("above" in rule) == ("below" in rule):
        raise ValueError("Choose exactly one luminance threshold")
    return [slice(i*WIDTH+x, i*WIDTH+x+w) for i in range(y, y+h)]


def signals(video, rules, pts):
    """Decode once, preserving the correspondence with ffprobe display order."""
    boxes = {key: region(rule) for key, rule in rules.items()}
    cmd = ["ffmpeg", "-v", "error", "-nostdin", "-i", str(video), "-map", "0:v:0",
           "-vf", f"scale={WIDTH}:{HEIGHT},format=gray", "-fps_mode", "passthrough",
           "-f", "rawvideo", "-"]
    result = []
    previous = {}
    with subprocess.Popen(cmd, stdout=subprocess.PIPE) as proc:
        try:
            for _ in pts:
                frame = proc.stdout.read(WIDTH*HEIGHT)
                if len(frame) != WIDTH*HEIGHT:
                    raise ValueError("Missing decoded frame")
                row = {"black": max(frame[::41]) < 12}
                for key, rule in rules.items():
                    pixels = b"".join(frame[s] for s in boxes[key])
                    if rule.get("motion"):
                        total = sum(abs(a-b) for a, b in zip(pixels, previous.get(key, pixels)))
                        previous[key] = pixels
                    else:
                        total = sum(pixels)
                    mean = total / len(pixels)
                    row[key] = mean > rule["above"] if "above" in rule else mean < rule["below"]
                result.append(row)
            if proc.stdout.read(1) or proc.wait():
                raise ValueError("Video and timestamp count disagree")
        finally:
            if proc.poll() is None:
                proc.kill()
    return result


def frame_interval(times, rows):
    if len(times) != len(rows) or len(times) < 5 or any(r["black"] for r in rows):
        raise ValueError("Missing or black frames")
    gaps = [b-a for a, b in zip(times, times[1:])]
    cadence = statistics.median(gaps)
    if not 0 < cadence <= 34 or min(gaps) <= 0 or max(gaps) > 1.75*cadence:
        raise ValueError("Frame cadence is too low or discontinuous")
    return cadence


def measure(trial_id, condition, times, rows):
    if condition not in CONDITIONS:
        raise ValueError("Unknown condition")
    cadence = frame_interval(times, rows)

    def transitions(key, rising):
        return [t for t, prev, cur in zip(times[1:], rows, rows[1:])
                if prev[key] != cur[key] and cur[key] == rising]

    jumps = transitions("air", True)
    lands = transitions("air", False)
    expected = int(condition.endswith("_jump"))
    if rows[0]["air"] or rows[-1]["air"] or len(jumps) != expected or len(lands) != expected:
        raise ValueError("Unexpected takeoff or landing count")

    trial = dict(id=trial_id, condition=condition)
    observed = dict(id=trial_id, frame_ms=cadence, takeoffs=len(jumps), landings=len(lands),
                    segment_ms=None, air_ms=None, press_ms=None, release_ms=None)
    if condition != "standing_jump":
        key = "motion" if condition == "rest" else "start"
        starts, ends = transitions(key, True), transitions("finish", True)
        if len(starts) != 1 or len(ends) != 1 or starts[0] >= ends[0]:
            raise ValueError("Ambiguous traversal")
        observed.update(start_ms=starts[0], finish_ms=ends[0], segment_ms=ends[0]-starts[0])
        if jumps:
            if not starts[0] <= jumps[0] < lands[0] <= ends[0]:
                raise ValueError("Jump outside segment")
            trial["jump_at_ms"] = jumps[0]-starts[0]
    if jumps:
        observed.update(takeoff_ms=jumps[0], landing_ms=lands[0], air_ms=lands[0]-jumps[0])
    return trial, observed


def write_lines(path, rows):
    output(path).write_text("".join(json.dumps(r, allow_nan=False) + "\n" for r in rows), encoding="utf-8")


def suggest(pts, rows):
    """Propose disjoint windows. Actual scoring still requires review."""
    edges = {key: [] for key in ("motion", "start", "finish", "air")}
    landings = []
    for i in range(1, len(rows)):
        for key in edges:
            if rows[i][key] and not rows[i-1][key]:
                edges[key].append(i)
        if not rows[i]["air"] and rows[i-1]["air"]:
            landings.append(i)

    candidates = []
    last = 0
    for finish in edges["finish"]:
        starts = [i for i in edges["start"] if last < i < finish]
        motions = [i for i in edges["motion"] if last < i < finish]
        last = finish
        if not starts and not motions:
            continue
        begin = starts[-1] if starts else motions[0]
        inside = any(begin <= i < finish for i in edges["air"])
        condition = "running_jump" if inside else "cruise" if starts else "rest"
        candidates.append((begin, finish, condition))

    for jump in edges["air"]:
        if any(first <= jump <= end for first, end, _ in candidates):
            continue
        land = next((i for i in landings if i > jump), None)
        if land is not None:
            candidates.append((jump, land, "standing_jump"))

    windows = []
    for begin, end, name in sorted(candidates):
        lo = max(pts[begin] - pts[0] - 100, windows[-1]["range_ms"][1] if windows else 0)
        hi = pts[end] - pts[0] + 100
        if hi > lo:
            windows.append(dict(condition=name, range_ms=[lo, hi]))
    return windows


def extract(directory, protocol):
    directory = output(directory)
    video = directory / "session.mkv"
    meta = json.loads((directory / "capture.json").read_bytes())
    if sha256(video) != meta["recording"]:
        raise ValueError("Recording fingerprint mismatch")
    if not all(protocol["settings"].get(key) for key in SETTINGS):
        raise ValueError("Incomplete control settings")
    pts = timestamps(video)
    rows = signals(video, protocol["detectors"], pts)
    if protocol.get("windows") == "auto":
        protocol = dict(protocol, windows=suggest(pts, rows), reviewed=False)
        output(directory / "candidates.json").write_text(json.dumps(protocol, indent=2), encoding="utf-8")
    if not protocol["windows"]:
        raise ValueError("No candidate windows. Check the detector regions.")
    trials, observations, excluded = [], [], []
    last = -1
    for n, window in enumerate(protocol["windows"], 1):
        begin, end = window["range_ms"]
        if not (math.isfinite(end) and 0 <= begin < end and begin >= last):
            raise ValueError("Windows must be ordered and disjoint")
        last = end
        key = f"{meta['session']}-{n:03}"
        if window.get("exclude"):
            excluded.append(dict(id=key, reason=window["exclude"]))
            continue
        indices = [i for i, t in enumerate(pts) if begin <= t-pts[0] < end]
        try:
            trial, obs = measure(key, window["condition"], [pts[i] for i in indices],
                                 [rows[i] for i in indices])
        except ValueError as exc:
            excluded.append(dict(id=key, reason=str(exc)))
        else:
            trials.append(trial)
            observations.append(obs)
    write_lines(directory / "inputs.jsonl", trials)
    write_lines(directory / "observations.jsonl", observations)
    write_lines(directory / "exclusions.jsonl", excluded)
    meta.update(settings=protocol["settings"], detectors=protocol["detectors"],
                reviewed=protocol.get("reviewed") is True, excluded=len(excluded))
    output(directory / "session.json").write_text(json.dumps(meta, indent=2), encoding="utf-8")
    return len(trials), len(excluded)
