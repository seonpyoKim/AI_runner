"""Generate two independent sets of artificial timing signals and run the pipeline."""
from datetime import datetime, timezone
import json
from pathlib import Path
import subprocess

from analysis.evaluation import ROOT, compare, freeze
from analysis.evaluation.report import save
from analysis.inventory import sha256
from analysis.measurements import CONDITIONS, extract
from analysis.storage import data_path, output, temporary_directory


def synthetic(directory, session):
    directory = output(directory)
    directory.mkdir()
    video = directory / "session.mkv"
    protocol = json.loads((ROOT / "fixtures/protocol.json").read_bytes())
    protocol.update(windows="auto")
    started = datetime.now(timezone.utc).isoformat()
    # Signals in 60 Hz frame units. These values are independent of the Rust CLI.
    noise = [-1, 1, 0, -1, 1] if session == "A" else [0, 2, 1, -1, 0]
    cmd = ["ffmpeg", "-v", "error", "-f", "rawvideo", "-pixel_format", "gray",
           "-video_size", "320x180", "-framerate", "60", "-i", "-", "-c:v", "ffv1", str(video)]
    with subprocess.Popen(cmd, stdin=subprocess.PIPE) as proc:
        for condition in CONDITIONS:
            for delta in noise:
                finish = 12 + (150 if condition == "rest" else 120) + delta
                for frame in range(180):
                    image = bytearray([90]) * (320 * 180)
                    signals = {10: condition == "rest" and frame == 12,
                               40: condition in ("cruise", "running_jump") and 12 <= frame < 16,
                               80: condition != "standing_jump" and finish <= frame < finish+4,
                               120: condition.endswith("_jump") and 42 <= frame < 78+delta}
                    for x, active in signals.items():
                        if active:
                            for y in range(10, 20):
                                image[y*320+x:y*320+x+10] = b"\xff"*10
                    proc.stdin.write(image)
        proc.stdin.close()
        if proc.wait():
            raise RuntimeError("Failed to generate artificial signal video")
    meta = dict(session=session, source="synthetic", build="artificial-signals-v1",
                recording=sha256(video), started=started)
    (directory / "capture.json").write_text(json.dumps(meta), encoding="utf-8")
    if extract(directory, protocol) != (20, 0):
        raise ValueError("Expected all twenty synthetic trials")
    reviewed = json.loads((directory / "candidates.json").read_bytes())
    if [w["condition"] for w in reviewed["windows"]] != [c for c in CONDITIONS for _ in noise]:
        raise ValueError("Artificial trial classification mismatch")
    reviewed["reviewed"] = True
    extract(directory, reviewed)


def demo(folder):
    a, b = folder / "A", folder / "B"
    synthetic(a, "A")
    freeze(a)
    synthetic(b, "B")
    return compare(a, b)


if __name__ == "__main__":
    with temporary_directory() as tmp:
        result = demo(Path(tmp))
        destination = data_path("demo")
        destination.mkdir(exist_ok=True, parents=True)
        save(destination, result)
        if result["status"] != "pass":
            raise SystemExit(1)
