"""Bounded, operator-initiated capture of the game window only."""
import argparse
from datetime import datetime, timezone
import json
import subprocess
import time

from analysis.capture import capture_args, timestamps
from analysis.inventory import client, sha256
from analysis.storage import data_path, output, tool_env


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("session", choices=["A", "B"])
    parser.add_argument("--seconds", type=int, default=480)
    args = parser.parse_args()
    if not 1 <= args.seconds <= 600:
        parser.error("choose 1..600 seconds")
    directory = data_path("sessions", args.session + datetime.now().strftime("-%Y%m%d-%H%M%S"))
    build = sha256(client())
    directory.mkdir(parents=True)
    print(f"Saving {args.session} to {directory}", flush=True)
    print("Switch to solo practice. Capture starts in 8 seconds. Ctrl+C cancels.", flush=True)
    time.sleep(8)
    video = directory / "session.mkv"
    start = datetime.now(timezone.utc).isoformat()
    subprocess.run(capture_args(video, args.seconds), env=tool_env(),
                   timeout=args.seconds + 20, check=True)
    if sha256(client()) != build:
        raise ValueError("Client changed during capture")
    pts = timestamps(video)
    if pts[-1] - pts[0] < args.seconds * 1000 - 500:
        raise ValueError("Capture ended early")
    metadata = dict(session=args.session, build=build, source="window", started=start,
                    recording=sha256(video), frames=len(pts), max_fps=60)
    output(directory / "capture.json").write_text(json.dumps(metadata, indent=2), encoding="utf-8")
    print(f"Captured {len(pts)} frames in {directory}")


if __name__ == "__main__":
    main()
