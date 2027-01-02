"""Test possible clocks without assuming the time unit or treating a record as a tick."""
from fractions import Fraction
from itertools import pairwise
from struct import iter_unpack

from analysis.inventory import timing_check
from analysis.replay import structure


def scan_clock(data, layout):
    """Screen aligned unsigned columns for absolute counters or accumulated deltas."""
    clocks = []
    if layout.records < 3:
        return clocks
    body = memoryview(data)[layout.records_at:layout.extras_at-4]
    for width, code in ((2, "H"), (4, "I")):
        fmt = "<" + code * (structure.RECORD_BYTES // width)
        for index, values in enumerate(zip(*iter_unpack(fmt, body))):
            field = dict(offset=index*width, width=width)
            if values[0] < values[-1] and all(x <= y for x, y in pairwise(values)):
                span = values[-1] - values[0]
                clocks.append(dict(**field, kind="nondecreasing", span=span,
                                   fits_total=matches_total(span, layout.total_word)))
            accumulated = sum(values)
            if matches_total(accumulated, layout.total_word):
                clocks.append(dict(**field, kind="summed_deltas", span=accumulated, fits_total=True))
    return clocks


def matches_total(value, total):
    return bool(total and value and abs(value-total) <= 1)


def cadence(rows):
    """Intersect possible raw units per record, allowing one unit and one record."""
    pairs = [(r["total_word"], r["records"]) for r in rows
             if r["status"] != "unresolved" and r["total_word"] and r["records"] > 1]
    if len(pairs) < 2:
        return dict(eligible=len(pairs), compatible=None)
    low = max(Fraction(total-1, count+1) for total, count in pairs)
    high = min(Fraction(total+1, count-1) for total, count in pairs)
    return dict(eligible=len(pairs), compatible=low <= high,
                largest_lower_bound=round(float(low), 5), smallest_upper_bound=round(float(high), 5))


def analyze(samples):
    rows, _ = structure.analyze(samples)
    stamps = []
    for sample, row in zip(samples, rows):
        if row["status"] == "unresolved":
            continue
        if sample.saved_ms is not None:
            stamps.append((sample.saved_ms, row["total_word"]))
        layout = structure.parse(sample.data)
        row.update(status="hypothesis", evidence=["VR-04", "VR-07", "VR-08"],
                   duration_ms=None, record_interval_ms=None,
                   clock_candidates=scan_clock(sample.data, layout))
    valid = [row for row in rows if row["status"] != "unresolved"]
    unique = len({s.digest for s in samples})
    counts = dict(parsed=len(valid), totals=timing_check(stamps, len(samples), unique),
                  fixed_interval={key: cadence([r for r in valid if r["group"] == key])
                                  for key in ("discovery", "check", "other")},
                  with_clock_candidates=sum(bool(r["clock_candidates"]) for r in valid),
                  with_total_match=sum(any(c["fits_total"] for c in r["clock_candidates"])
                                       for r in valid))
    return rows, counts
