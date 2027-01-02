"""Screen existing 1080p recordings for running jumps. Proposals require visual review."""
import argparse
from bisect import bisect_left
from collections import Counter
import json
from pathlib import Path

from analysis.holds import GROUPS, group, load_capture
from analysis.measurements import frame_interval, standing
from analysis.storage import output


def detect(frame):
    return standing.detect(frame, extra_keys=((287, 145), (302, 145)))


def screen(pts, rows):
    """Keep rejected HUD rises distinct from contact failures and actual attempts."""
    if len(pts) != len(rows) or any(b <= a for a, b in zip(pts, pts[1:])):
        raise ValueError("Invalid frame times")
    events = []
    for i in range(1, len(pts)):
        if not rows[i]["jump"] or rows[i-1]["jump"]:
            continue
        t = pts[i]
        event = {"hud_on_ms": t}
        events.append(event)
        # A continuous forward cue alone cannot prove stable speed.
        left = bisect_left(pts, t-1500)
        right = bisect_left(pts, t+820)
        if t-pts[0] < 1500 or right == len(pts):
            event["reason"] = "Incomplete approach or follow-through"
            continue
        if not all(r["forward_only"] for r in rows[left:right]):
            event["reason"] = "No uninterrupted forward-only interval"
            continue
        before = bisect_left(pts, t-150)
        off = next((j for j in range(i, right) if not rows[j]["jump"]), right)
        if off == right or any(r["jump"] for r in rows[before:i]+rows[off:right]):
            event["reason"] = "Overlapping or incomplete cue"
            continue
        event.update(hud_off_ms=pts[off], hud_duration_ms=pts[off]-t)
        try:
            start, stop = standing.contact_edges(rows[before:right], i-before, off-before)
            start += before
            stop += before
            if off >= stop:
                raise ValueError("Late cue offset")
            clip = slice(start-1, stop+2)
            cadence = frame_interval(pts[clip], rows[clip])
            frame_interval(pts[left:right], rows[left:right])
        except ValueError as error:
            event["reason"] = str(error)
            continue
        event.update(takeoff_ms=pts[start], landing_ms=pts[stop], air_ms=pts[stop]-pts[start],
                     frame_ms=cadence, press_ms=None, release_ms=None)
    return events


def summary(events):
    cues = [r for r in events if "hud_duration_ms" in r]
    timed = [r for r in cues if "air_ms" in r]
    counts = Counter(map(group, timed))
    return dict(rises=len(events), isolated=len(cues), timed=len(timed),
                by_hold={g: counts[g] for g in GROUPS},
                rejected=dict(Counter(r["reason"] for r in events if "reason" in r)))


def inspect(directory):
    directory = output(directory)
    meta = load_capture(directory)
    video = output(directory / "session.mkv")
    pts, rows = [], []
    for start in range(0, 600_000, 75_000):
        times, signals = standing.decode(video, start, start+75_000, detector=detect)
        pts.extend(times)
        rows.extend(signals)
        if len(rows) >= meta["frames"]:
            break
    if len(rows) != meta["frames"]:
        raise ValueError("Decoded frame count differs from capture")
    events = screen(pts, rows)
    report = dict(recording=meta["recording"], reviewed=False, summary=summary(events), events=events)
    output(directory / "running-screen.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    return report["summary"]


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("session", type=Path, nargs="+")
    for session in parser.parse_args().session:
        print(json.dumps(inspect(session)))
