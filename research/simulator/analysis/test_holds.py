import json
from pathlib import Path
import subprocess
import unittest

from analysis import holds
from analysis.capture import timestamps
from analysis.measurements import standing
from analysis.storage import temporary_directory


class HoldTests(unittest.TestCase):
    def test_end_frame_kept_on_millisecond_clock(self):
        with temporary_directory() as tmp:
            path = Path(tmp) / "sample.mkv"
            # The last timestamp is just before the interval ends.
            subprocess.run(["ffmpeg", "-v", "error", "-f", "lavfi", "-i",
                            "color=gray:s=1920x1080:r=50:d=0.1", "-c:v", "ffv1",
                            str(path)], check=True)
            pts, rows = standing.decode(path, 0, 81, detector=holds.detect)
            self.assertEqual(pts, timestamps(path))
            self.assertEqual(pts[-1], 80)
            self.assertEqual(len(rows), 5)
            self.assertTrue(all(r["boot"] is None for r in rows))

    def test_detector_separates_control_and_foot_masks(self):
        frame = bytearray([180] * (320 * 240 * 3))
        for y in (75, 220):
            p = (y * 320 + 80) * 3
            frame[p:p+6] = bytes([47, 33, 45] * 2)
        for y in range(143, 148):
            p = (y * 320 + 282) * 3
            frame[p:p+30] = bytes([10, 60, 255] * 10)
        self.assertFalse(standing.detect(frame)["moving"])
        row = holds.detect(frame)
        self.assertTrue(row["moving"])
        self.assertFalse(row["air"])
        self.assertEqual(row["boot"], 220)

    def test_selection_and_exclusion(self):
        times = list(range(0, 600, 20))
        rows = [dict(jump=5 <= i < 9, air=6 <= i < 24, black=False,
                     moving=False, boot=45 if i == 13 else 225) for i in range(30)]
        valid, excluded = holds.collect(times, rows)
        self.assertEqual(excluded, [])
        record, = valid
        self.assertEqual((record["hud_duration_ms"], record["air_ms"], record["lift_px"]),
                         (80, 360, 180))
        self.assertIsNone(record["release_ms"])
        for key, value in (("moving", True), ("black", True), ("jump", True), ("boot", None)):
            modified = rows.copy()
            modified[13] = {**rows[13], key: value}
            accepted, rejected = holds.collect(times, modified)
            self.assertFalse(accepted)
            self.assertTrue(rejected)
        for i in range(9, 24):
            rows[i]["jump"] = True
        self.assertEqual(holds.collect(times, rows)[1][0]["reason"], "Late cue offset")
        with self.assertRaisesRegex(ValueError, "frame times"):
            holds.collect([0] + times[:-1], rows)

    def test_fit_and_score_without_retuning(self):
        def row(hold):
            return dict(hud_duration_ms=hold, air_ms=400 + min(hold, 300),
                        lift_px=110 + min(hold, 300)/10, frame_ms=20)

        records = [row(hold) for hold in (50, 100, 300, 350)] * 5
        models = holds.calibrate(records)
        self.assertEqual(holds.predict(models["air_ms"]["continuous"], 250), 650)
        self.assertEqual(holds.predict(models["air_ms"]["continuous"], 500), 700)
        self.assertEqual(holds.predict(models["air_ms"]["bands"], 75), 450)
        frozen = json.dumps(models)
        scores = holds.compare([dict(row(200), air_ms=620), row(350)], models)
        self.assertEqual(scores["short"]["n"], 0)
        self.assertEqual(scores["intermediate"]["n"], 1)
        self.assertEqual(scores["long"]["n"], 1)
        self.assertEqual(scores["all"]["air_ms"]["continuous"],
                         dict(mae=10, bias=-10, worst=20))
        self.assertEqual(json.dumps(models), frozen)
        with self.assertRaisesRegex(ValueError, "five"):
            holds.calibrate(records[1:])

    def test_screen_coverage_and_independence(self):
        peaks = [dict(lift_px=v) for v in (90, 96, 97, 105, 98)]
        self.assertEqual(holds.peak_coverage(peaks, 3), 3)
        self.assertEqual(holds.peak_coverage(peaks, 4), 2)
        lock = dict(build="same", recording="first", created="2000-01-01T01:00:00+00:00")
        b = dict(build="same", recording="second", started="2000-01-02T01:00:00+00:00")
        holds.check_holdout(lock, b)
        for key, value in (("build", "changed"), ("recording", "first"), ("started", lock["created"])):
            with self.assertRaises(ValueError):
                holds.check_holdout(lock, {**b, key: value})
