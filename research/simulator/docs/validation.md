# Running the independent timing check

Use [the protocol](methodology.md) for conditions, endpoints and interpretation. All commands assume PowerShell in `research/simulator` and the release build from the [quick start](../README.md).

## 1. Acquire calibration footage

Start after the player has entered solo practice. Confirm the selected character and a flat, unobstructed segment with visible boundaries. Avoid menus, overlays and chat. Use the installed game normally and leave both camera and equipment unchanged. Aim for five clean repetitions of each condition. Leave a stationary interval before each start from rest.

```powershell
python -m analysis.capture A --seconds 480
```

There is an eight-second lead-in. Capture ends automatically and accepts at most 600 seconds. The [FFmpeg gfxcapture source](https://ffmpeg.org/ffmpeg-filters.html#gfxcapture) targets only trgame.exe, without audio or a cursor. It does not fall back to the desktop. If capture fails, stop using that recording. Use official VR playback for qualitative inspection if available. A missing window, black output or inaccessible recording cannot establish timing.

Set `$a` to the printed session directory under `sessions/` in the [private storage root](../README.md#configure-private-storage). It contains `session.mkv` and `capture.json` with the recording hash, build fingerprint, capture time and decoded frame count. A failed acquisition might leave an incomplete video. Only use a complete capture with metadata.

## 2. Configure and review the measurement

```powershell
Copy-Item -LiteralPath fixtures/protocol.json -Destination "$a\protocol.json"
```

The example boxes apply only to artificial signals. The analyst selects fixed regions using the actual A footage scaled to 320 × 180 grayscale. Record all seven control settings in the local protocol. Use pseudonyms for private details. Set `windows` to `"auto"` and keep `reviewed` false.

| Detector | Meaning of an active region |
| --- | --- |
| motion | First forward movement from a stationary start |
| start | The near reference line passes the character at speed |
| finish | The far reference line passes the character |
| air | Feet are clear of the ground until contact |

Use boxes as `[left, top, width, height]` and one threshold per region, `above` or `below`, on the 0–255 scale. With `motion` set to true a detector uses mean absolute change from the previous frame. Otherwise it uses mean brightness. The visual proxy for each event must be repeatable. These simple detectors may fail with lighting changes, shadows, animation or camera motion. Leave those cases unverified if independent frame review cannot confirm the edges.

```powershell
python -m analysis.measurements "$a" "$a\protocol.json"
```

Automatic proposals pair finish crossings with preceding start crossings or movement onsets. Airborne intervals inside a traversal suggest running jumps. Isolated airborne intervals suggest standing jumps. The result is always initially unreviewed. Check `candidates.json` against every attempted trial, including missing proposals. Adjust disjoint, ordered windows in milliseconds relative to the first frame. Use an `exclude` string on a window to document an invalid trial. Record all omissions. Check edges against the original footage, including at least one frame on each side. Mark the candidates reviewed only after checking conditions and trial boundaries.

```powershell
python -m analysis.measurements "$a" "$a\candidates.json"
```

Inspect `observations.jsonl` and `exclusions.jsonl`. Absolute event times are frame presentation timestamps in milliseconds. Press and release times remain null. Exclude visual artifacts, missing or extra events, black frames, median frame intervals over 34 ms and gaps above 1.75 times the median. Repeated timestamps invalidate the entire clip. Review any detector changes on A before freezing. Never tune detectors on B.

## 3. Freeze the model before acquiring B

```powershell
python -m analysis.evaluation freeze "$a"
```

Five accepted observations per condition are required. Rest and cruise determine the time to reach the speed cap for a segment of length one. Writing R and C for the respective medians in seconds, the cap is 1/C and ramp time is 2(R − C) when R ≤ 2C, otherwise R²/(2C). R below C contradicts the model. The standing-jump median is rounded to the nearest simulation tick. Running jumps contribute no fitted parameters.

The freeze records model, simulator, input and observation hashes, controls, detector rules and the eligibility thresholds. Preserve the release executable. A new executable or changed calibration requires a new freeze and independent holdout.

## 4. Acquire and score the holdout

```powershell
python -m analysis.capture B --seconds 480
```

Set `$b` to the new directory. Reuse the unchanged automatic protocol from A after independently confirming the same build and conditions. Discard mismatched sessions. Review the new candidate windows as above without consulting predictions.

```powershell
python -m analysis.measurements "$b" "$a\protocol.json"
# Review the B candidates locally before the next command.
python -m analysis.measurements "$b" "$b\candidates.json"
python -m analysis.evaluation compare "$a" "$b"
```

Comparison runs Rust twice and checks identical output. It rejects reused footage, a holdout that predates freezing and changed controls. The local B folder receives `predictions.jsonl`, `summary.json` and `report.html`. Inspect the process exit status. A failed or unverified result exits nonzero. A missing group or fewer than five valid trials cannot pass. Treat exclusions as a coverage limitation. After seeing B, any tuning requires a fresh holdout.

## Recorded verification

**SYN-01 · Validated on artificial signals only.** Two 60 Hz signal videos each contain 20 labeled trials. Their independent timing variations exercise the whole path from decoding to the [offline report](../reports/synthetic.html). Each holdout endpoint used five observations. The mean absolute error was 13.4 ms and the maximum absolute error was 33 ms for each endpoint. These values reflect deliberately varied fixture timings.

**LIVE-01 and LIVE-02 · Pilot only.** Window capture and full decoding succeeded. Reproduce the local stationary subset with `python -m analysis.measurements.standing "$a" 80000 92000`. This uses the recorded 1080p camera, outfit and visible control panel. It writes a separate exploratory file. Review the [observations and limitations](evidence.md) before reuse. The four-condition calibration and independent holdout remain incomplete.
