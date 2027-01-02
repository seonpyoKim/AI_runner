# Reading the local replay archive

## Scope and reproduction

The study uses the 2024 archive in [VR-01 to VR-04](evidence.md). From the lab directory with [private storage configured](../README.md#configure-private-storage), run the following command.

```powershell
python -B -m analysis.replay structure
```

The command reads the game-managed originals, prints aggregate counts and writes private JSONL under `replay/<collection digest>/` in the configured storage root. The digest covers file hashes, assigned groups and matched save timestamps. Repeated runs on the same inputs replace the corresponding report. Unknown layouts receive an error reason. A partial result produces a nonzero exit code.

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
