import os
from pathlib import Path
from string import ascii_uppercase
import unittest
from unittest.mock import patch

from analysis import storage
from analysis.capture import capture_args
from analysis.evaluation import compare, freeze
from analysis.measurements import extract, write_lines
from analysis.storage import data_path, output, root, temporary_directory, tool_env


def different_drive(base):
    letter = next(c for c in ascii_uppercase if c != base.drive[0].upper())
    return Path(f"{letter}:/unavailable")


class StorageTests(unittest.TestCase):
    def test_missing_or_invalid_configuration_stops_writes(self):
        with patch.object(storage, "CONFIG") as config:
            config.read_text.side_effect = FileNotFoundError
            with self.assertRaisesRegex(FileNotFoundError, "storage.example.toml"):
                temporary_directory()
            config.read_text.side_effect = None
            for text in ("[invalid", "", "storage = 1", "[storage]\nroot = ''",
                         "[storage]\nroot = 42", "[storage]\nroot = 'relative'"):
                config.read_text.return_value = text
                with self.subTest(text=text), self.assertRaises(ValueError):
                    data_path("sessions")

    def test_configured_root_with_spaces(self):
        with temporary_directory() as folder:
            base = Path(folder) / "sample workspace"
            config = Path(folder) / "storage.toml"
            with patch.object(storage, "CONFIG", config):
                config.write_text(f"[storage]\nroot = '{base}'", encoding="utf-8-sig")
                self.assertEqual(data_path("sessions"), base / "sessions")
                self.assertEqual(data_path("tools"), base / "tools")
                self.assertEqual(storage.scratch(), base / "tmp")

    def test_reject_repository_as_data_root(self):
        with patch.object(storage, "CONFIG") as config:
            config.read_text.return_value = f"[storage]\nroot = '{storage.LAB}'"
            with self.assertRaisesRegex(ValueError, "outside the repository"):
                root()

    def test_environment_cannot_redirect_research(self):
        base = root()
        other = str(different_drive(base))
        with patch.dict(os.environ, dict(LOCALAPPDATA=other, TEMP=other, TMP=other, TMPDIR=other)):
            self.assertEqual(root(), base)
            with temporary_directory() as folder:
                self.assertEqual(Path(folder).parent, base / "tmp")
            env = tool_env()
            for key in ("TMP", "TEMP", "TMPDIR"):
                self.assertEqual(Path(env[key]), base / "tmp")
            self.assertEqual(os.environ["TEMP"], other)

    def test_reject_external_destinations_before_processing(self):
        base = root()
        other = different_drive(base)
        for fn, args in [(capture_args, (other / "video.mkv", 5)), (extract, (other, {})),
                         (write_lines, (other / "trials.jsonl", [])), (freeze, (other,)),
                         (compare, (base, other))]:
            with self.subTest(fn=fn.__name__), self.assertRaisesRegex(ValueError, "configured drive"):
                fn(*args)

    def test_missing_drive_and_junction_escape(self):
        base = root()
        with patch.object(Path, "is_dir", return_value=False):
            with self.assertRaisesRegex(OSError, "unavailable"):
                temporary_directory()
        with patch.object(Path, "resolve", return_value=different_drive(base)):
            with self.assertRaisesRegex(ValueError, "outside"):
                root()
        with patch.object(Path, "resolve", side_effect=[base, different_drive(base)]):
            with self.assertRaisesRegex(ValueError, "outside"):
                output(base / "sessions")
