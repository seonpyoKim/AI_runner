"""Offline research on the local replay archive. Never include source names in reports."""
from dataclasses import dataclass
from hashlib import sha256
import json
import re

from analysis.inventory import is_speed
from analysis.storage import data_path, output, root


@dataclass(frozen=True)
class Sample:
    digest: str
    group: str
    data: bytes
    saved_ms: int | None


def archive(directory):
    """Split by content hash, independently of any candidate fields inside the file."""
    files = []
    for path in directory.iterdir():
        if not path.is_file() or path.suffix.lower() != ".rec":
            continue
        data = path.read_bytes()
        stamp = re.search(r"[0-9]{13}$", path.stem)
        ms = int(stamp[0]) if stamp else None
        if ms is not None and abs(ms*1_000_000 - path.stat().st_mtime_ns) > 10_000_000:
            ms = None
        files.append((sha256(data).hexdigest(), is_speed(path.stem), data, ms))
    if not files:
        raise ValueError("No replay files found")
    if len({row[0] for row in files}) != len(files):
        raise ValueError("Duplicate replay content would contaminate the split")
    samples = []
    speed = 0
    for digest, exact, data, ms in sorted(files):
        group = "other"
        if exact:
            group = "discovery" if speed < 8 else "check"
            speed += 1
        samples.append(Sample(digest, group, data, ms))
    return samples


def save(samples, stage, rows):
    """Keep a separate result set for each input collection and split."""
    identity = [(s.digest, s.group, s.saved_ms) for s in samples]
    key = sha256(json.dumps(identity).encode()).hexdigest()
    directory = data_path("replay", key)
    path = output(directory / (stage + ".jsonl"))
    if not path.is_relative_to(root()):
        raise ValueError("Replay results must stay under storage.root")
    directory.mkdir(parents=True, exist_ok=True)
    payload = "".join(json.dumps(row, sort_keys=True, allow_nan=False) + "\n" for row in rows)
    path.write_text(payload, encoding="utf-8")
