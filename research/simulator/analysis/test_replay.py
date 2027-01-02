import json
from pathlib import Path
from struct import pack_into
import unittest

from analysis.replay import Sample, archive, structure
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
