import unittest

from analysis.measurements import running, standing


class RunningScreenTests(unittest.TestCase):
    def setUp(self):
        self.pts = list(range(0, 3000, 20))
        self.rows = [dict(forward_only=True, air=101 <= i < 131, jump=100 <= i < 108,
                          black=False) for i in range(len(self.pts))]

    def test_forward_only_and_extra_keys(self):
        frame = bytearray([160] * (320 * 240 * 3))
        for x, y in ((287, 83), (302, 145)):
            for row in range(y-2, y+3):
                pos = (320*row + x-5)*3
                frame[pos:pos+30] = bytes([10, 80, 235] * 10)
            self.assertTrue(standing.detect(frame)["moving"])
            self.assertEqual(running.detect(frame)["forward_only"], y == 83)

    def test_hud_and_contact_are_independent(self):
        event, = running.screen(self.pts, self.rows)
        self.assertEqual(event["hud_duration_ms"], 160)
        self.assertEqual((event["takeoff_ms"], event["landing_ms"], event["air_ms"]),
                         (2020, 2620, 600))
        self.assertIsNone(event["press_ms"])
        self.assertEqual(running.summary([event])["by_hold"],
                         {"short": 0, "intermediate": 1, "long": 0})
        self.rows[101]["air"] = False
        self.rows[102]["air"] = False
        result = running.summary(running.screen(self.pts, self.rows))
        self.assertEqual((result["isolated"], result["timed"]), (1, 0))

    def test_drop_partial_approach_other_controls_and_extra_jump(self):
        self.assertIn("Incomplete", running.screen(self.pts[40:], self.rows[40:])[0]["reason"])
        self.rows[60]["forward_only"] = False
        self.assertEqual(running.summary(running.screen(self.pts, self.rows))["isolated"], 0)
        self.rows[60]["forward_only"] = True
        self.rows[120]["jump"] = True
        events = running.screen(self.pts, self.rows)
        self.assertEqual(len(events), 2)
        self.assertTrue(all("reason" in event for event in events))

    def test_late_cue_and_bad_timestamps(self):
        with self.assertRaisesRegex(ValueError, "frame times"):
            running.screen([0] + self.pts[:-1], self.rows)
        times = [t if t < 2200 else t+70 for t in self.pts]
        self.assertIn("cadence", running.screen(times, self.rows)[0]["reason"])
        self.rows[60]["black"] = True
        self.assertIn("black", running.screen(self.pts, self.rows)[0]["reason"])
        self.rows[60]["black"] = False
        for i in range(108, 131):
            self.rows[i]["jump"] = True
        self.assertEqual(running.screen(self.pts, self.rows)[0]["reason"], "Late cue offset")
