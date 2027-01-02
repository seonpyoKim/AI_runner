# Reading the local replay archive

## Scope and reproduction

The study uses the 2024 archive in [VR-01 to VR-04](evidence.md). From the lab directory with [private storage configured](../README.md#configure-private-storage), run the following commands.

```powershell
python -B -m analysis.replay structure
python -B -m analysis.replay timing
python -B -m analysis.replay events
```

Each stage reads the game-managed originals, prints aggregate counts and writes private JSONL under `replay/<collection digest>/` in the configured storage root. The digest covers file hashes, assigned groups and matched save timestamps. Repeated runs on the same inputs replace the corresponding report. Unknown layouts receive an error reason. A partial parse produces a nonzero exit code. A successful run only confirms that the analysis completed.

We sorted distinct files by SHA-256 and used the first eight exact Speed filenames for discovery. The next four checked the frozen rule. The other 76 files tested how far it generalized. The entire archive had already contributed to the inventory, so this is an internal consistency check. Filenames, raw bytes, individual records and REA output stay private.

## Framing

All offsets are zero-based. Integers below are little-endian. The reader skips the variable field without interpreting or exporting it. The byte accounting describes one observed family of files. It does not establish the meaning of the contents.

| Location | Representation | Observed use |
| --- | --- | --- |
| 0 | u32 | Prefix marker 12 |
| 4 | u32 | Candidate grouping value, 5001 for all 12 exact Speed files |
| 36 | u32 | Candidate total, units unknown |
| 44 | u32 | 400 or 401, unreliable as a pointer |
| 400 | u8 | Constant 2 in this archive |
| 401 | u16 | Variable field length L in bytes |
| 403 | L bytes | Skipped |
| 403 + L | 28 bytes | Uninterpreted |
| 431 + L | u32 | Main count N |
| 435 + L | N × 88 bytes | Main section |
| 435 + L + 88N | u32 | Additional count M |
| 439 + L + 88N | M × 360 bytes | Additional section through end of file |

The expected file length is `439 + L + 88*N + 360*M`. The reader checks bounds before reading either count. Matching length does not detect arbitrary changes inside a record.

## Discovery and counterexamples

The initial rule treated the word at 44 as the location of L and assumed one final zero word. We fixed that interpretation before checking the other 80 files.

| Group | Initial matches | Revised matches | Main records |
| --- | ---: | ---: | ---: |
| Speed discovery | 8/8 | 8/8 | 10,758 |
| Speed check | 4/4 | 4/4 | 5,451 |
| Other filenames | 61/76 | 76/76 | 110,668 |

Six files had 400 at offset 44 and still stored L at 401. Another nine had trailing sections. Four had M = 1 and five had M = 2. The revised formula accounts for every byte of all 88 files, including 126,877 main records and 14 additional records. The exceptions informed the revision, so it still needs an independent archive to check generality.

## Timing hypotheses

Run `python -B -m analysis.replay timing` to reproduce the checks below. The results in `timing.jsonl` keep duration and sampling interval in milliseconds unknown.

**H9 · Total duration.** Treat the word T at offset 36 as an unsigned candidate total. Two files have T = 0. In the 85 comparable consecutive saves, a 10 ms unit never exceeded the available time. The assumption of separate, promptly saved runs and the limits of this test are explained in [VR-04](evidence.md). Shorter units also fit.

**H10 · Regular sampling.** If the main records span the whole run at a common cadence, a single ratio of raw units per record should work across files. Allow an error of one unit in T and one record in N. For each positive T and N greater than one, the allowed range is `[(T-1)/(N+1), (T+1)/(N-1)]`. Intersect these ranges with exact arithmetic.

| Group | Eligible | Largest lower bound | Smallest upper bound | Common ratio |
| --- | ---: | ---: | ---: | --- |
| Speed discovery | 8 | 5.51274 | 5.24472 | None |
| Speed check | 4 | 5.44167 | 5.17287 | None |
| Other filenames | 74 | 7.61051 | 4.79509 | None |

Both Speed groups independently contradict this narrow model. Missing records, partial coverage, a different meaning of T or a variable rate could all account for it. Do not assign evenly spaced times by dividing T by N.

**H11 · Event timing.** For each 88-byte record, read naturally aligned little-endian unsigned 16-bit and 32-bit columns. Look for a nonconstant, nondecreasing counter or a column whose sum matches a positive T within one raw unit. A file needs at least three records. No column passed in any of the 88 files. This screen does not cover resets, packed fields or other representations. It cannot determine whether recording was event-driven.

## Static evidence

We checked the 24 existing REA string reports against PE-01. The original six-character cutoff missed short extension strings. A narrower `inspect-file-strings` pass on the closed client used offset 18,199,323, length 853 and minimum length four, with the default UTF-8 and UTF-16LE encodings. The resulting [PE-03](evidence.md) observation connects an extension filter with replay-related labels.

The initial REA trace exceeded the 330 s startup limit. For [PE-04](evidence.md) we repeated the literal `loadRecordSyncDataSetFile` query on the same executable with Ghidra 12.2. We set `REA_GHIDRA_STARTUP_TIMEOUT_MS` to `3600000` for that invocation and allowed 3,660 s for the outer process. Default auto-analysis and the trace completed in 924.9 s overall.

The five distinct strings matched both prior string inventories for that query. One mentions `endTime`. No matching procedure or incoming reference to the start of any of those strings was reported. The trace was untruncated, but it did not check interior addresses. The result leaves the association between `endTime` and offset 36 unresolved.

This executable can differ from the writer of the 2024 archive. Neither a log label nor the file size proves a current code path or a physical unit.

## Jump and position candidates

The events stage screens the main section for two directly readable representations. These are exploratory tests, independent of the airtimes in the gameplay videos.

- A byte column must use only 0 and 1 or only 0 and 255. Record complete low-to-high-to-low intervals by record index. An isolated transition at a file boundary is insufficient.
- A vector candidate needs three consecutive aligned little-endian float32 values per record. All components must be zero or have magnitude between 0.000001 and 1,000,000 throughout the file. At least one component must change. These are screening limits with no assumed world scale.

Neither representation passed in any of the 88 files. This leaves packed flags, other numerical representations and the role of the extra section open. The screen makes no claim that the files contain no jump information. A synthetic test detects an unlabeled pulse and a rising and falling coordinate without assigning a jump to either.

Each line of `events.jsonl` identifies a source by digest, carries the earlier structural and clock checks and lists candidate offsets. The field `jump_status` remains `unverified`. Input, second press, airborne state, takeoff, landing, airtime, position and vertical speed remain null. Unknown values must stay out of simulator calibration and training labels.

## What would resolve the unknowns

1. Compare the official completion times for several of the same files with distinct values at offset 36. Keep the display precision and test a conversion on separate files. A match would only address total duration.
2. To label a clock or action, match a replay to independently timed footage of that exact run. Include a no-jump segment, isolated presses and a second jump. Check ordering, missed cues and false positives on another matched run before reporting validated fields.
3. The current gameplay captures do not match any archived run. Their airtime ranges cannot supply missing labels. Keep the Rust model and ML datasets unchanged until the checks pass.
