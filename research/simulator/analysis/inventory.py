"""Local, read-only evidence inventory. Only aggregate observations go to stdout."""
import argparse
from collections import Counter
import ctypes
from datetime import date
import hashlib
from itertools import pairwise
import json
from pathlib import Path
import re
import statistics

from analysis.probe import rea
from analysis.storage import data_path


def client():
    import winreg
    with winreg.OpenKey(winreg.HKEY_CURRENT_USER, r"Software\TalesRunner") as key:
        directory = winreg.QueryValueEx(key, "GAMEDIR0")[0]
    return Path(directory) / "trgame.exe"


def sha256(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def recordings():
    buf = ctypes.create_unicode_buffer(32768)
    if ctypes.windll.shell32.SHGetFolderPathW(None, 5, None, 0, buf):
        raise OSError("Documents folder unavailable")
    return Path(buf.value) / "\ud14c\uc77c\uc988\ub7f0\ub108" / "\ubc84\ucd94\uc5bc\ub370\uc774\ud130"


def length_correlation(pairs):
    if not pairs:
        return None
    counts, sizes = zip(*pairs)
    if len(set(counts)) < 2 or len(set(sizes)) < 2:
        return None
    return round(statistics.correlation(counts, sizes), 3)


def timing_check(stamps, total, unique):
    """Compare possible durations with the gap between consecutive saves."""
    result = dict(matched_saves=len(stamps), intervals=None)
    # A copy, edited timestamp or incomplete header can break the ordering.
    # Never silently bridge a missing entry or match a file with itself.
    if total < 2 or len(stamps) != total or unique != total or len({t for t, _ in stamps}) != total:
        return result
    gaps = [(end-start, count) for (start, _), (end, count) in pairwise(sorted(stamps))
            if count > 0]
    result["intervals"] = len(gaps)
    result["longer_than_gap"] = {
        str(rate): sum(count*1000 > rate*gap for gap, count in gaps)
        for rate in (100, 60, 50)
    }
    return result


def is_speed(stem):
    return re.fullmatch(r"(?:\uc2a4\ud53c\ub4dc|speed)[0-9]{13}", stem, re.I) is not None


def inventory(directory):
    years, by_hash, prefixes = Counter(), {}, set()
    exact_headers, all_pairs, speed_pairs, stamps = Counter(), [], [], []
    speed = 0
    for path in directory.iterdir():
        if path.suffix.lower() != ".rec" or not path.is_file():
            continue
        info = path.stat()
        years[date.fromtimestamp(info.st_mtime).year] += 1
        data = path.read_bytes()
        candidate = "\uc2a4\ud53c\ub4dc" in path.stem or "speed" in path.stem.lower()
        speed += int(candidate)
        if len(data) >= 40:
            count = int.from_bytes(data[36:40], "little")
            all_pairs.append((count, len(data)))
            if is_speed(path.stem):
                exact_headers[int.from_bytes(data[4:8], "little")] += 1
                speed_pairs.append((count, len(data)))
            suffix = re.search(r"[0-9]{13}$", path.stem)
            if suffix:
                stamp = int(suffix[0])
                if abs(stamp*1_000_000 - info.st_mtime_ns) <= 10_000_000:
                    stamps.append((stamp, count))
        prefixes.add(data[:4])
        digest = hashlib.sha256(data).hexdigest()
        by_hash[digest] = candidate or by_hash.get(digest, False)
    return dict(modified=years, files=sum(years.values()), unique=len(by_hash),
                speed_names=speed, unique_candidates=sum(by_hash.values()),
                distinct_four_byte_prefixes=len(prefixes), exact_headers=exact_headers,
                length_correlation=length_correlation(all_pairs),
                exact_speed_correlation=length_correlation(speed_pairs),
                zero_counts=sum(n == 0 for n, _ in all_pairs),
                timing=timing_check(stamps, sum(years.values()), len(by_hash)))


def labels(path):
    """Count literal hints. A substring does not identify a function or its units."""
    digest = sha256(path)
    size = path.stat().st_size
    directory = data_path("evidence", digest)
    terms = ("jump", "gravity", "accel", "velocity", "timestep", ".rec", "replay")
    counts = dict.fromkeys(terms, 0)
    ids = []
    chunk = 2 * 1024 * 1024
    for start in range(0, size, chunk):
        evidence = rea(directory, str(start), "inspect-file-strings", path,
                       "--offset", str(start), "--length", str(min(chunk, size - start)),
                       "--min-length", "6", "--detail", "complete")
        if evidence["subject"]["identity"]["sha256"] != digest:
            raise ValueError("Build changed during analysis")
        ids.append(evidence["evidence_id"])
        for row in evidence["normalized_result"]["strings"]:
            value = row["value"].lower()
            for term in terms:
                counts[term] += int(term in value)
    return dict(build=digest, matches=counts, evidence=ids)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--labels", action="store_true", help="Run offline REA on the closed client")
    args = parser.parse_args()
    print(json.dumps(inventory(recordings())))
    if args.labels:
        print(json.dumps(labels(client())))
