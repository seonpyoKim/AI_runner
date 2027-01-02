"""Look for literal state and position fields. Record index is never a gameplay clock."""
from struct import iter_unpack

from analysis.replay import structure, timing


def state_intervals(values):
    """Return complete high intervals of a plain byte flag, ending at the first low."""
    if set(values) not in ({0, 1}, {0, 255}):
        return []
    start = None
    intervals = []
    for i in range(1, len(values)):
        if values[i] and not values[i-1]:
            start = i
        if not values[i] and start is not None:
            intervals.append([start, i])
            start = None
    return intervals


def vector_offsets(body):
    """Screen aligned float triples for direct coordinates, with no assumed world axes."""
    fields = structure.RECORD_BYTES // 4
    plausible = []
    changing = []
    for values in zip(*iter_unpack("<" + "f"*fields, body)):
        plausible.append(all(x == 0 or 1e-6 <= abs(x) <= 1e6 for x in values))
        changing.append(any(x != values[0] for x in values))
    return [4*i for i in range(len(plausible)-2)
            if all(plausible[i:i+3]) and any(changing[i:i+3])]


def analyze(samples):
    rows, _ = timing.analyze(samples)
    for sample, row in zip(samples, rows):
        if row["status"] == "unresolved":
            continue
        body = memoryview(sample.data)[row["records_at"]:row["extras_at"]-4]
        flags = []
        vectors = []
        if row["records"] >= 3:
            for offset in range(structure.RECORD_BYTES):
                intervals = state_intervals(body[offset::structure.RECORD_BYTES])
                if intervals:
                    flags.append(dict(offset=offset, index_intervals=intervals))
            vectors = vector_offsets(body)
        # Neither a pulse nor an arc identifies a specific action. No independent
        # label in the historical archive connects these fields to an input.
        row.update(flag_candidates=flags, vector_candidates=vectors,
                   jump_status="unverified", time_ms=None, jump_pressed=None,
                   press_ms=None, release_ms=None, second_press_ms=None,
                   airborne=None, takeoff_ms=None, landing_ms=None, air_ms=None,
                   position=None, vertical_speed=None)
        row["evidence"].append("VR-09")
    valid = [r for r in rows if r["status"] != "unresolved"]
    counts = dict(parsed=len(valid), records=sum(r["records"] for r in valid),
                  with_flags=sum(bool(r["flag_candidates"]) for r in valid),
                  with_vectors=sum(bool(r["vector_candidates"]) for r in valid),
                  with_clock_and_flag=sum(bool(r["clock_candidates"] and r["flag_candidates"])
                                          for r in valid),
                  verified_jumps=None)
    return rows, counts
