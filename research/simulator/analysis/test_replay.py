from contextlib import redirect_stdout
from io import StringIO
import json
from pathlib import Path
from struct import pack_into
import unittest
from unittest.mock import patch

from analysis.replay import Sample, archive, events, structure, timing
from analysis.replay.__main__ import main
from analysis.storage import temporary_directory


def fixture(count=5, extra=0, variable=b"synthetic", word=401, total=200, course=5001):
    start = 403 + len(variable) + 32
    end = start + count*88
    data = bytearray(end + 4 + extra*360)
    pack_into("<II", data, 0, 12, course)
    pack_into("<I", data, 36, total)
    pack_into("<I", data, 44, word)
    pack_into("<BH", data, 400, 2, len(variable))
    data[403:403+len(variable)] = variable
    pack_into("<I", data, start-4, count)
    pack_into("<I", data, end, extra)
    return data


class ReplayStructureTests(unittest.TestCase):
    def test_declared_ranges_account_for_every_byte(self):
        for extra in (0, 1, 2):
            for size in (0, 3, 19):
                for word in (400, 401):
                    data = fixture(7, extra, bytes(size), word)
                    layout = structure.parse(data)
                    self.assertEqual(layout.records_at, 435 + size)
                    self.assertEqual(layout.records, 7)
                    self.assertEqual(layout.extras_at, 435 + size + 7*88 + 4)
                    self.assertEqual(layout.extras_at + layout.extras*360, len(data))
                    self.assertEqual(layout.matches_initial_rule(), word == 401 and extra == 0)

    def test_reject_truncation_lengths_and_marker_changes(self):
        data = fixture(extra=1)
        for i in (0, 402, 403, 441, 750, len(data)-1):
            with self.assertRaises(ValueError):
                structure.parse(data[:i])
        with self.assertRaises(ValueError):
            structure.parse(data + bytes(1))
        for pos, size in ((0, 1), (44, 4), (400, 1), (401, 2), (440, 4), (884, 4)):
            altered = data.copy()
            altered[pos:pos+size] = bytes([255])*size
            with self.assertRaises(ValueError):
                structure.parse(altered)

    def test_split_uses_exact_names_and_stable_hash_order(self):
        with temporary_directory() as tmp:
            directory = Path(tmp)
            for i in range(12):
                (directory / f"Speed{10**12+i}.rec").write_bytes(fixture(total=100-i))
            path = directory / "Speed Plus1000000000012.rec"
            path.write_bytes(fixture(total=101))
            samples = archive(directory)
            self.assertEqual([s.digest for s in samples], sorted(s.digest for s in samples))
            rows, info = structure.analyze(samples)
            self.assertEqual([info[k]["files"] for k in ("discovery", "check", "other")], [8, 4, 1])
            self.assertNotIn("synthetic", json.dumps(rows))
            self.assertNotIn("Speed", json.dumps(info))
            path.write_bytes(fixture(total=100))
            with self.assertRaisesRegex(ValueError, "Duplicate"):
                archive(directory)

    def test_unreadable_input_has_a_reason(self):
        rows, info = structure.analyze([Sample("sample", "other", b"short", None)])
        self.assertEqual(rows[0]["status"], "unresolved")
        self.assertEqual(info["other"]["accounted"], 0)


class ReplayTimingTests(unittest.TestCase):
    def test_clocks_and_delta_candidates_are_unconfirmed(self):
        data = fixture()
        section = structure.parse(data)
        for i in range(5):
            pack_into("<IH", data, section.records_at + 88*i, 50*i, 40)
        rows, info = timing.analyze([Sample("test", "check", data, None)])
        self.assertEqual(info["with_total_match"], 1)
        hits = {(r["kind"], r["offset"], r["width"]) for r in rows[0]["clock_candidates"]}
        self.assertIn(("nondecreasing", 0, 4), hits)
        self.assertIn(("summed_deltas", 4, 2), hits)
        self.assertIsNone(rows[0]["duration_ms"])
        self.assertIsNone(rows[0]["record_interval_ms"])

    def test_decreasing_and_missing_values_are_not_clocks(self):
        data = fixture(total=0)
        for i in range(5):
            pack_into("<I", data, 444 + 88*i, 100-i)
        samples = [Sample("a", "other", data, 1000), Sample("b", "other", b"short", 2000)]
        rows, info = timing.analyze(samples)
        self.assertFalse(rows[0]["clock_candidates"])
        self.assertEqual(rows[1]["status"], "unresolved")
        self.assertIsNone(info["totals"]["intervals"])
        self.assertIsNone(info["fixed_interval"]["other"]["compatible"])

    def test_interval_requires_a_common_intersection(self):
        def candidate(total, count):
            return dict(total_word=total, records=count, status="hypothesis")

        rows = [candidate(500, 100), candidate(750, 150)]
        self.assertTrue(timing.cadence(rows)["compatible"])
        rows.append(candidate(800, 100))
        self.assertFalse(timing.cadence(rows)["compatible"])
        self.assertIsNone(timing.cadence([candidate(0, 10), candidate(100, 1)])["compatible"])


class ReplayEventTests(unittest.TestCase):
    def test_complete_flag_intervals_only(self):
        self.assertEqual(events.state_intervals([1, 0, 1, 1, 0, 1]), [[2, 4]])
        self.assertEqual(events.state_intervals([0, 255, 0, 255, 0]), [[1, 2], [3, 4]])
        self.assertEqual(events.state_intervals([0, 1, 2, 0]), [])
        self.assertEqual(events.state_intervals([1, 1, 1]), [])

    def test_synthetic_signal_is_not_a_labeled_jump(self):
        data = fixture()
        start = structure.parse(data).records_at
        for i, y in enumerate((0, 3, 4, 3, 0)):
            pack_into("<IB", data, start + 88*i, i*50, int(y > 0))
            pack_into("<fff", data, start + 88*i + 8, i*0.5, y, 1.0)
        rows, counts = events.analyze([Sample("s", "check", data, None)])
        row, = rows
        self.assertIn({"offset": 4, "index_intervals": [[1, 4]]}, row["flag_candidates"])
        self.assertIn(8, row["vector_candidates"])
        self.assertEqual(counts["with_clock_and_flag"], 1)
        self.assertIsNone(counts["verified_jumps"])
        for key in ("time_ms", "airborne", "press_ms", "takeoff_ms", "landing_ms",
                    "air_ms", "position", "vertical_speed", "second_press_ms"):
            self.assertIsNone(row[key])
        pack_into("<f", data, start+8, float("nan"))
        altered, _ = events.analyze([Sample("s", "check", data, None)])
        self.assertNotIn(8, altered[0]["vector_candidates"])

    def test_all_commands_are_deterministic_and_keep_names_private(self):
        with temporary_directory() as tmp:
            folder = Path(tmp)
            clip = folder / "private-name.rec"
            original = fixture()
            clip.write_bytes(original)
            for stage in ("structure", "timing", "events"):
                reports = []
                for _ in range(2):
                    console = StringIO()
                    with patch("analysis.replay.__main__.recordings", return_value=folder), \
                            patch("analysis.replay.data_path", side_effect=folder.joinpath), \
                            patch("sys.argv", ["replay", stage]), redirect_stdout(console):
                        main()
                    report, = folder.glob(f"replay/*/{stage}.jsonl")
                    reports.append(report.read_bytes())
                    self.assertNotIn(clip.stem, console.getvalue())
                    self.assertNotIn(clip.stem, report.read_text())
                    self.assertNotIn("digest", console.getvalue())
                self.assertEqual(*reports)
            self.assertEqual(clip.read_bytes(), original)
