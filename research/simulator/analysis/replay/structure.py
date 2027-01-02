"""Test file framing separately from the meaning of record contents."""
from collections import Counter
from dataclasses import asdict, dataclass
from struct import unpack_from

LENGTH_OFFSET = 401
RECORD_BYTES = 88
EXTRA_BYTES = 360


@dataclass(frozen=True)
class Layout:
    map_word: int
    total_word: int
    word_44: int
    variable_bytes: int
    records_at: int
    records: int
    extras_at: int
    extras: int

    def matches_initial_rule(self):
        return self.word_44 == LENGTH_OFFSET and self.extras == 0


def parse(data):
    """Account for every byte without reading the variable field as a name."""
    if len(data) < LENGTH_OFFSET + 2:
        raise ValueError("Short prefix")
    marker, map_word = unpack_from("<II", data)
    word_44 = unpack_from("<I", data, 44)[0]
    if marker != 12 or word_44 not in (400, 401) or data[400] != 2:
        raise ValueError("Unrecognized prefix")
    size = unpack_from("<H", data, LENGTH_OFFSET)[0]
    start = LENGTH_OFFSET + 2 + size + 32
    if start + 4 > len(data):
        raise ValueError("Incomplete variable field or metadata")
    count = unpack_from("<I", data, start-4)[0]
    tail = start + count * RECORD_BYTES
    if tail + 4 > len(data):
        raise ValueError("Incomplete main section")
    extra = unpack_from("<I", data, tail)[0]
    if tail + 4 + extra * EXTRA_BYTES != len(data):
        raise ValueError("Unexpected trailing length")
    return Layout(map_word, unpack_from("<I", data, 36)[0], word_44, size,
                  start, count, tail + 4, extra)


def analyze(samples):
    rows = []
    for sample in samples:
        row = dict(digest=sample.digest, group=sample.group, size=len(sample.data))
        try:
            layout = parse(sample.data)
        except ValueError as error:
            row.update(status="unresolved", reason=str(error))
        else:
            row.update(status="observed", initial=layout.matches_initial_rule(), **asdict(layout))
        rows.append(row)
    counts = {}
    for name in ("discovery", "check", "other"):
        group = [row for row in rows if row["group"] == name]
        valid = [r for r in group if r["status"] == "observed"]
        counts[name] = dict(files=len(group), initial=sum(r["initial"] for r in valid),
                            accounted=len(valid), main=sum(r["records"] for r in valid),
                            extra_counts=dict(Counter(r["extras"] for r in valid)),
                            map_5001=sum(r["map_word"] == 5001 for r in valid))
    return rows, counts
