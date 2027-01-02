import json
import os
from pathlib import Path
import unittest

from analysis.inventory import inventory, timing_check
from analysis.storage import temporary_directory


class ArchiveTests(unittest.TestCase):
    def test_save_order_uses_the_later_word_and_skips_zeros(self):
        stamps = [(4000, 0), (3000, 100), (1000, 900), (5000, 50)]
        self.assertEqual(timing_check(stamps, 4, 4), dict(
            matched_saves=4, intervals=2, longer_than_gap={"100": 0, "60": 0, "50": 0}))
        stamps.append((6000, 60))
        self.assertEqual(timing_check(stamps, 5, 5)["longer_than_gap"],
                         {"100": 0, "60": 0, "50": 1})
        stamps.append((7000, 101))
        self.assertEqual(timing_check(stamps, 6, 6)["longer_than_gap"],
                         {"100": 1, "60": 1, "50": 2})

    def test_ambiguous_order_is_inconclusive(self):
        stamps = [(1000, 100), (2000, 80)]
        for entries, total, unique in ((stamps, 3, 3), (stamps, 2, 1),
                                       (stamps * 2, 4, 4), ([], 0, 0)):
            self.assertIsNone(timing_check(entries, total, unique)["intervals"])

    def test_aggregate_only_and_changed_modification_time(self):
        with temporary_directory() as tmp:
            folder = Path(tmp)
            for i, prefix in enumerate(("Speed", "Speed", "Other2")):
                stamp = 1_600_000_000_000 + i * 1000
                path = folder / f"{prefix}{stamp}.rec"
                data = bytearray(50+i)
                data[36:40] = (i*70).to_bytes(4, "little")
                path.write_bytes(data)
                os.utime(path, ns=(stamp*1_000_000,) * 2)
            result = inventory(folder)
            self.assertEqual(result["exact_speed_correlation"], 1)
            self.assertEqual(result["zero_counts"], 1)
            self.assertEqual(result["timing"]["matched_saves"], 3)
            self.assertEqual(result["timing"]["intervals"], 2)
            self.assertNotIn(str(stamp), json.dumps(result))
            self.assertNotIn("Other2", json.dumps(result))
            os.utime(path, ns=((stamp+100)*1_000_000,) * 2)
            self.assertIsNone(inventory(folder)["timing"]["intervals"])
            path.write_bytes(b"short")
            self.assertIsNone(inventory(folder)["timing"]["intervals"])
