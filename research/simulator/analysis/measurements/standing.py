"""Exploratory timing for an independently reviewed 1080p stationary interval.

The visible HUD is an annotation aid. Nothing here accesses live input or game
memory. The two regions are specific to the camera and outfit in LIVE-01.
"""
import argparse
import re
import statistics
import subprocess
import tempfile
from pathlib import Path

from analysis.measurements import measure, write_lines
from analysis.storage import output, scratch


def decode(video, start_ms, stop_ms, *, detector=None):
    if not 0 <= start_ms < stop_ms <= start_ms + 75_000:
        raise ValueError("Select up to 75 seconds of reviewed footage")
    if detector is None:
        detector = detect
    # Trim in milliseconds before logging. An output duration can round away
    # the final frame of a variable-rate interval.
    graph = ("crop=1280:960:640:0,scale=320:240,format=rgb24,settb=1/1000,"
             f"trim=end_pts={stop_ms-start_ms},showinfo")
    cmd = ["ffmpeg", "-nostdin", "-hide_banner", "-ss", str(start_ms/1000), "-i", str(video),
           "-vf", graph, "-fps_mode", "passthrough", "-f", "rawvideo", "-"]
    rows = []
    size = 320*240*3
    with tempfile.TemporaryFile(dir=scratch()) as log, subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=log) as proc:
        try:
            while frame := proc.stdout.read(size):
                if len(frame) != size:
                    raise ValueError("Partial frame")
                rows.append(detector(frame))
            if proc.wait():
                raise ValueError("Cannot decode selected window")
            log.seek(0)
            pts = [start_ms + int(n) for n in re.findall(rb"showinfo.*? n:\s*\d+ pts:\s*(-?\d+)", log.read())]
        finally:
            if proc.poll() is None:
                proc.kill()
    if not rows or len(pts) != len(rows):
        raise ValueError("No matching presentation timestamps")
    return pts, rows


def detect(frame, *, extra_keys=()):
    def active(x, y):
        patches = [(i*320+x-5)*3 for i in range(y-2, y+3)]
        return sum(sum(frame[p+2:p+30:3])-sum(frame[p:p+30:3]) for p in patches) > 85*50

    ground = False
    for y in range(215, 235):
        left = (y*320+65)*3
        if sum(max(frame[p:p+3]) < 60 for p in range(left, left+90, 3)) >= 2:
            ground = True
            break
    forward = active(287, 83)
    other = any(active(x, y) for x, y in [(271,98), (302,98), (287,98), (287,129), *extra_keys])
    return dict(air=not ground, black=max(frame[::397]) < 12, jump=active(287, 114),
                moving=forward or other, forward_only=forward and not other)


def contact_edges(rows, start, end):
    """Locate an independent departure and stable return around a visible cue."""
    launch = next((i for i in range(max(1,start-1), min(start+3,len(rows)))
                   if not rows[i-1]["air"] and rows[i]["air"]), None)
    if launch is None:
        raise ValueError("No independent takeoff near the cue")
    land = next((i for i in range(launch+1, len(rows)) if not rows[i]["air"]), None)
    if land is None or land+1 >= len(rows) or rows[land+1]["air"] or end > land:
        raise ValueError("Missing stable landing")
    if sum(r["jump"] for r in rows[launch-1:land+2]) != end-start:
        raise ValueError("Ambiguous input sequence")
    return launch, land


def observations(pts, rows):
    if len(pts) != len(rows) or any(b <= a for a, b in zip(pts, pts[1:])):
        raise ValueError("Invalid frame times")
    if any(r["moving"] for r in rows):
        raise ValueError("Movement indicator visible in stationary interval")
    if rows[0]["jump"] or rows[-1]["jump"]:
        raise ValueError("Truncated indicator")
    edges = [i for i in range(1, len(rows)) if rows[i]["jump"] != rows[i-1]["jump"]]
    records = []
    for start, end in zip(edges[::2], edges[1::2]):
        launch, land = contact_edges(rows, start, end)
        segment = slice(launch-1, land+2)
        _, record = measure(f"pilot-{len(records)+1}", "standing_jump", pts[segment], rows[segment])
        record.update(hud_on_ms=pts[start], hud_off_ms=pts[end], hud_duration_ms=pts[end]-pts[start])
        records.append(record)
    return records


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("session", type=Path)
    parser.add_argument("start_ms", type=int)
    parser.add_argument("stop_ms", type=int)
    args = parser.parse_args()
    args.session = output(args.session)
    records = observations(*decode(args.session / "session.mkv", args.start_ms, args.stop_ms))
    if not records:
        parser.error("No visible jump cues")
    write_lines(args.session / "standing-pilot.jsonl", records)
    air = [r["air_ms"] for r in records]
    print(f"Exploratory only. n={len(air)}, median={statistics.median(air)} ms, range={min(air)}..{max(air)} ms")
