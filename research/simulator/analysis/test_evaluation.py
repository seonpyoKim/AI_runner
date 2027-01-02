import json
from pathlib import Path
import unittest

from analysis.evaluation import compare, freeze, score
from analysis.evaluation.demo import demo
from analysis.evaluation.report import render
from analysis.measurements import CONDITIONS
from analysis.storage import temporary_directory


class EvaluationTests(unittest.TestCase):
    def test_full_benchmark_and_frozen_controls(self):
        with temporary_directory() as tmp:
            root = Path(tmp)
            result = demo(root)
            self.assertEqual(result["source"], "synthetic")
            self.assertEqual(result["status"], "pass")
            self.assertEqual(len(result["metrics"]), 5)
            for row in result["metrics"]:
                self.assertEqual(row["n"], 5)
                self.assertGreater(row["mae"], 0)
                self.assertLess(row["mae"], row["limit"])
            html = render(result)
            self.assertIn("Gameplay remains unverified", html)
            self.assertNotIn("B-001", html)

            a, b = root / "A", root / "B"
            with self.assertRaises(FileExistsError):
                freeze(a)
            path = b / "session.json"
            meta = json.loads(path.read_bytes())
            for key, value in (("build", "other"), ("source", "window"), ("reviewed", False),
                               ("started", "2001-01-01T00:00:00+00:00")):
                path.write_text(json.dumps({**meta, key: value}))
                with self.assertRaises(ValueError):
                    compare(a, b)
            path.write_text(json.dumps(meta))
            (a / "model.json").write_text("{}")
            with self.assertRaisesRegex(ValueError, "Frozen"):
                compare(a, b)

    def test_failure_and_missing_cases(self):
        groups = {c: [] for c in CONDITIONS}
        self.assertTrue(all(m["status"] == "unverified" for m in score(groups, {})))
        predictions = {}
        for i in range(5):
            groups["rest"].append(dict(id=i, frame_ms=16, segment_ms=1000, takeoffs=0, landings=0))
            predictions[i] = dict(condition="rest", segment_ms=1032, takeoffs=0, landings=0)
            self.assertEqual(score(groups, predictions)[0]["status"], "pass" if i == 4 else "unverified")
        predictions[0]["segment_ms"] += 1
        self.assertEqual(score(groups, predictions)[0]["status"], "fail")
        predictions[0].update(segment_ms=1000, takeoffs=1)
        self.assertEqual(score(groups, predictions)[0]["status"], "fail")
        del predictions[0]
        with self.assertRaisesRegex(ValueError, "coverage"):
            score(groups, predictions)
