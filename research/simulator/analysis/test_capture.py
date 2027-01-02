import subprocess
import unittest
from pathlib import Path

from analysis.capture import capture_args, timestamps
from analysis.storage import data_path, temporary_directory


class CaptureTests(unittest.TestCase):
    def test_window_only(self):
        cmd = capture_args(data_path("sessions", "out.mkv"), 10)
        graph = cmd[cmd.index("-filter_complex") + 1]
        self.assertIn("window_exe='(?i)^trgame[.]exe$'", graph)
        self.assertNotIn("monitor", graph)
        self.assertIn("-an", cmd)
        self.assertIn("-n", cmd)
        self.assertEqual(cmd[cmd.index("-t") + 1], "10")

    def test_variable_timestamp_round_trip(self):
        with temporary_directory() as d:
            path = Path(d) / "signals.mkv"
            cmd = capture_args(path, 1)
            cmd[cmd.index("-filter_complex") + 1] = (
                "color=gray:s=160x90:r=60:d=1,select='not(eq(n,10))',format=yuv420p[v]")
            subprocess.run(cmd, check=True)
            pts = timestamps(path)
            self.assertEqual(len(pts), 59)
            self.assertAlmostEqual(pts[10] - pts[9], 33, delta=1)
            self.assertAlmostEqual(pts[-1], 983, delta=1)
