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

## Separate H4 standing-jump comparison

Use this shorter procedure for the [visible hold study](research-hypotheses.md). It does not run or certify the four-condition simulator. The detector assumes the reviewed 1920 × 1080 view, dark footwear and a visible control panel. Check the camera, key bindings and character against the footage. Keep all settings and the location fixed. Record each intended hold separately if possible. Allow a full landing between presses. Pauses between blocks only help identify the blocks.

1. Run `python -m analysis.capture A --seconds 75`. Collect short, intermediate and sustained holds in solo practice. Inspect the contact frames, jump indicator, peak and absence of other actions. Set `$a` to that private session directory.
2. Before recording B, run `python -m analysis.holds "$a"`. This writes the accepted events and exclusions to `h4-observations.jsonl` and `h4-exclusions.jsonl`. Review the events and the one-time `h4-frozen.json` fit. Start over with fresh recordings if the method changes.
3. Run `python -m analysis.capture B --seconds 75`. Vary the order and sample around A's candidate boundaries. Review B independently and set `$b` to its directory. Manually check that controls and conditions still match.
4. Run `python -m analysis.holds "$a" "$b"`. The tool checks recording hashes, build, acquisition order, frame counts and reproducibility of the A fit. It scores all candidates on the same B events and saves `h4-summary.json`. Missing coverage leaves the comparison incomplete. Review the accepted and rejected events against the video before interpreting scores.

The cue is the visible jump indicator. Its offset must precede landing. The code rejects ambiguous takeoff, unstable landing, additional controls, incomplete cues, missing boot detections and bad timing within a jump. For the secondary screen measurement it subtracts the highest observed position of the lower edge of the boot mask from reference row 225 at quarter scale. Verify the mask visually whenever the background changes.

Each recording needs at least five accepted samples per displayed duration group (under 100 ms, 100 to under 300 ms, 300 ms or more). These reporting groups are separate from the fitted boundaries. For each endpoint, minimize absolute error on A among the following candidates.

- One common median.
- Three ordered medians with at least two samples per band and cuts halfway between distinct adjacent durations.
- A nondecreasing line through two observations with duration capped at an observed value. Search the possible caps and pairs on A.

Compare mean absolute error (MAE) and signed bias (prediction minus observation). Require an overall improvement larger than one median frame interval for airtime or three quarter-scale pixels for the screen measurement to distinguish two models. These are study decisions. They do not measure engine precision. The additional `peak_coverage` calculation counts the fewest fixed screen positions needed to approximate all observed peaks within each listed tolerance. It uses no hold labels and cannot identify game states.

## Screen existing running footage

Run `python -m analysis.measurements.running "$pilot" "$a" "$b"` with one or more private session directories. The command checks each capture's source, hash and frame count. It writes a separate unreviewed `running-screen.json` with cue timestamps and rejection reasons. Existing stationary measurements stay intact.

For the reviewed HUD layout, require forward alone among the directional and dash controls from 1,500 ms before a jump cue through the next 820 ms. Reject another jump cue in the preceding 150 ms or following 820 ms. These windows screen candidate clips. They do not define an acceleration time or a maximum jump duration. Reuse the stationary foot-contact detector, require a visible release before landing, and check frame cadence, black frames and stable contact. Missing contact or unreadable footage can hide a valid attempt.

Inspect the approach, track, takeoff and landing independently. Check speed with stable reference crossings. Reject turns, pads, extra presses, collisions and uncertain approaches. This tool never scores a recording. The pilot remains outside fitting and scoring. See [LIVE-05](evidence.md#running-jump-screen) for the coverage check.

## Recorded verification

**SYN-01 · Validated on artificial signals only.** Two 60 Hz signal videos each contain 20 labeled trials. Their independent timing variations exercise the whole path from decoding to the [offline report](../reports/synthetic.html). Each holdout endpoint used five observations. The mean absolute error was 13.4 ms and the maximum absolute error was 33 ms for each endpoint. These values reflect deliberately varied fixture timings.

**LIVE-01 and LIVE-02 · Pilot only.** Window capture and full decoding succeeded. Reproduce the local stationary subset with `python -m analysis.measurements.standing "$a" 80000 92000`. This uses the recorded 1080p camera, outfit and visible control panel. It writes a separate exploratory file. Review the [observations and limitations](evidence.md) before reuse. The four-condition calibration and independent holdout remain incomplete.
