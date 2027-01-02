import json
from pathlib import Path
import subprocess
import unittest

from analysis.inventory import sha256
from analysis.measurements import extract, measure
from analysis.storage import temporary_directory

FIXTURE = Path(__file__).resolve().parents[1] / "fixtures/protocol.json"


class MeasurementTests(unittest.TestCase):
    def test_signal_video_through_jsonl(self):
        with temporary_directory() as tmp:
            directory = Path(tmp)
            path = directory / "session.mkv"
            filters = "color=c=gray:s=320x180:r=60:d=3"
            for x, start, stop in [(40, 15, 18), (80, 135, 138), (120, 45, 80)]:
                filters += f",drawbox=x={x}:y=10:w=10:h=10:c=white:t=fill:enable='between(n,{start},{stop})'"
            subprocess.run(["ffmpeg", "-loglevel", "error", "-f", "lavfi", "-i", filters,
                            "-c:v", "ffv1", str(path)], check=True)
            meta = dict(session="A", recording=sha256(path), source="synthetic")
            (directory / "capture.json").write_text(json.dumps(meta))
            protocol = json.loads(FIXTURE.read_bytes())
            self.assertEqual(extract(directory, protocol), (1, 0))
            inputs = json.loads((directory / "inputs.jsonl").read_bytes())
            obs = json.loads((directory / "observations.jsonl").read_bytes())
            self.assertEqual(inputs, dict(id="A-001", condition="running_jump", jump_at_ms=500))
            self.assertEqual((obs["air_ms"], obs["segment_ms"]), (600, 2000))
            self.assertIsNone(obs["press_ms"])
            self.assertEqual(extract(directory, dict(protocol, windows="auto", reviewed=True)), (1, 0))
            candidate = json.loads((directory / "candidates.json").read_bytes())
            self.assertFalse(candidate["reviewed"])
            self.assertEqual(candidate["windows"][0]["condition"], "running_jump")
            self.assertFalse(json.loads((directory / "session.json").read_bytes())["reviewed"])
            protocol["windows"] *= 2
            with self.assertRaisesRegex(ValueError, "disjoint"):
                extract(directory, protocol)

    def test_bad_timing_and_events(self):
        times = list(range(0, 200, 20))
        rows = [dict(air=2 <= i < 8, black=False) for i in range(10)]
        self.assertEqual(measure("t", "standing_jump", times, rows)[1]["air_ms"], 120)
        with self.assertRaisesRegex(ValueError, "cadence"):
            measure("t", "standing_jump", times[:-1]+[270], rows)
        rows[4]["air"] = False
        with self.assertRaisesRegex(ValueError, "count"):
            measure("t", "standing_jump", times, rows)
        rows[1]["black"] = True
        with self.assertRaisesRegex(ValueError, "black"):
            measure("t", "standing_jump", times, rows)

    def test_plain_runs(self):
        rows = [dict(air=False, black=False, start=i==1, motion=i==2, finish=i==8)
                for i in range(10)]
        for condition, duration in (("rest", 120), ("cruise", 140)):
            trial, obs = measure("x", condition, list(range(0, 200, 20)), rows)
            self.assertEqual(obs["segment_ms"], duration)
            self.assertNotIn("jump_at_ms", trial)
