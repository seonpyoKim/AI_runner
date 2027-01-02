# Evidence ledger · updated 2027-01-03

## Observed

**VR-01 · Local archive.** Run `python -m analysis.inventory` from the research directory. All 88 files have distinct SHA-256 values and 2024 modification dates. Filename substrings suggest 25 Speed candidates. Exactly 12 match the plain map name followed by 13 digits. These 12 share a little-endian value of 5001 at byte 4. This is a high-confidence grouping observation, an unconfirmed map identifier and no proof of track geometry.

**VR-02 · Unknown timing.** The unsigned little-endian word at byte 36 correlates with file length across 88 samples (Pearson r = 0.996). This observation alone cannot distinguish duration, a count or a size. No in-race timestamps, physical inputs, coordinates or current-build equivalence have been established. Keep these files outside calibration and holdout scoring.

**VR-03 · Save order.** Reading the final 13 digits of each filename as Unix milliseconds placed all 88 files within 8 ms of their respective modification times. This identifies a likely file save clock. It supplies no in-race timestamps. All files predate the current window recordings. The read-only inventory uses a 10 ms tolerance and skips the interval comparison if a file has a missing header, mismatched time, repeated timestamp or duplicate content. A copied archive can fail this check.

**VR-04 · Candidate duration units.** Within the 12 exact Speed filenames, the correlation from VR-02 fell to 0.303. Two of the 88 files had a zero word at offset 36. We sorted the archive by save time, then compared the later file's nonzero word with the gap since the previous save. This gave 85 comparisons. Use `python -m analysis.inventory` to reproduce the aggregate counts.

| Assumed units per second | Implied durations longer than the gap |
| ---: | ---: |
| 100 | 0 of 85 |
| 60 | 16 of 85 |
| 50 | 17 of 85 |

If each file represents a separate run saved promptly at completion, its duration should fit inside that gap. Delayed saves, overlapping recordings and multiple files from one run could break this assumption. A 10 ms unit fits this bound, as would shorter units. The comparison cannot establish that the word encodes elapsed time. Check several distinct completion times in the official viewer against the same files before using any conversion. Even a verified total time would leave jump input, takeoff, landing and position fields unresolved.

**VR-05 · Corroborated within the archive, 2027-01-03.** The [initial framing rule](replay-format.md#discovery-and-counterexamples) matched the eight discovery files and all four reserved Speed files. It failed on 15 of the other 76 files.

**VR-06 · Observed, 2027-01-03.** A [revised byte layout](replay-format.md#framing) explains the exact lengths of all 88 files using two counts, 88-byte main records and 360-byte additional records. The revised layout was derived from this archive. Byte accounting alone cannot establish time, movement or input semantics.

**PE-01 · Installed build.** Windows x64 trgame.exe, FileVersion 1.1.382.1, SHA-256 `9d1352d3b77d01cf39146f93f936478e4f3a065cac475db21915f173cc4bc834`. This identifies the local file only. [PROBE-01](toolchain.md) passed before inspection.

**PE-02 · Offline string inventory.** With the game closed, run `python -m analysis.inventory --labels`. REA 7.2.0 inspected 24 consecutive windows up to 2 MiB each with minimum length six, UTF-8 and UTF-16LE. Counts include repeated matches and unrelated systems. Boundary splits can omit matches. The four windows with hits have these unique local evidence ID prefixes. The command prints full IDs in file order.

| Evidence prefix | jump | gravity | accel | velocity | timestep | .rec | replay |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| ev_c93db2f5c725 | 104 | 18 | 10 | 17 | 0 | 1 | 0 |
| ev_d6d7f8189f70 | 133 | 37 | 39 | 82 | 0 | 0 | 4 |
| ev_9aa070080e3e | 3 | 3 | 1 | 2 | 1 | 0 | 0 |
| ev_bda495c5843b | 63 | 11 | 3 | 6 | 0 | 0 | 0 |

**PE-03 · Observed, 2027-01-03.** The PE-02 report with prefix `ev_d6d7f818` contains record loading and end-time labels. The narrower REA report `ev_c5dd8515` also contains the REC extension and wildcard in that window. A separate `ev_6adf095d` hit is a filename alone. The [offline check](replay-format.md#static-evidence) supplies no field mapping or time unit.

**PE-04 · Observed, 2027-01-03.** The [longer Ghidra trace](replay-format.md#static-evidence) on PE-01 completed in 924.9 s. REA evidence `ev_165be0e8` reproduced the five reader strings in PE-02 and PE-03. Ghidra resolved no references to their start addresses. This does not establish that the strings are unused or identify the end-time field.

**VR-07 · Conditional finding, 2027-01-03.** A single ratio of the candidate total to the main record count is incompatible with both Speed groups under the [H10 tolerances](replay-format.md#timing-hypotheses). This only tests complete coverage with common spacing.

**VR-08 · Observed, 2027-01-03.** The H11 direct integer screen found no usable clock in 88 files. The on-disk order alone cannot time gameplay events.

**VR-09 · Observed, 2027-01-03.** Across 126,877 main records in 88 files, no byte flag or float triplet passed the [direct representation checks](replay-format.md#jump-and-position-candidates). Jump count, timing and coordinates remain unknown. Detection on synthetic records confirms only the implementation of these checks.

## Hypotheses to test

| ID | Timing hypothesis | Independent check |
| --- | --- | --- |
| H1 | Constant forward acceleration followed by a speed cap approximates a start. | Compare rest and cruise times over the same segment. Test an extra intermediate line before claiming the acceleration curve. |
| H2 | One airborne duration fits standing and running jumps. | Compare the two holdout groups separately. |
| H3 | A jump preserves full-speed horizontal motion. | Compare running-jump traversals against predictions calibrated on plain cruise runs. |

These are deliberately simple model assumptions. PE-02 cannot identify a live code path, a time step, units or constants. No client code or artwork is used in the model.

See [H4–H8 and the proposed comparisons](research-hypotheses.md) for alternatives motivated by player reports, equipment options and LIVE-02. H2 remains the constant-duration baseline for comparison with [LIVE-03 and LIVE-04](#standing-jump-hold-study).

## Session A pilot

**LIVE-01 · Observed.** A user-stopped window capture on 2027-01-02 yielded 399.843 seconds of decodable 1920 × 1080 video with 19,623 distinct presentation timestamps. The post-capture executable hash matched PE-01. The final recording was remuxed without re-encoding after the early stop. No raw footage or per-trial identifiers are published.

**LIVE-02 · Exploratory.** Ten stationary single jumps at one location yielded a median apparent airtime of 614.5 ms, mean 632.0 ms, sample SD 47.5 ms and range 577–716 ms. The HUD jump indicator remained lit for 104–208 ms. Longer displayed holds tended to accompany longer airborne intervals in this sample. Physical input times, causality and transfer to straight running remain unknown. The stationary location was near a bend. No matched set of reference-line crossings has been verified.

The local pilot uses a camera-specific dark footwear threshold with visual review of the frames bracketing departure and return. The HUD cue selects candidate events. Keep the pilot outside formal calibration and holdout scoring.

## Standing jump hold study

**LIVE-03 · Exploratory calibration.** Two fresh 75-second window recordings on Speed matched PE-01. The [H4 procedure](validation.md#separate-h4-standing-jump-comparison) uses the duration of the visible jump indicator and a separate footwear mask for takeoff and landing. The median frame interval was 21 ms. The pilot contributed no fitting or scoring data.

A contained 3,603 frames and 51 rising indicator edges. We retained 36 stationary jumps. Nine candidates lacked a clear takeoff, four showed other controls and two had incomplete windows. A pooled two positions on the straight after the player moved between blocks. Short and sustained holds came from different positions. This confounds their comparison within A.

We froze the candidate models, detection rules and comparison thresholds before recording B. With displayed duration `h` in milliseconds, the constant airtime prediction was 687 ms. The three medians were 542, 646 and 708 ms with cuts at 104.5 and 177 ms. The capped line predicted `500 + min(h, 208)` ms. These estimates describe the sample. In particular, no accepted hold spanned the gap between 208 and 395 ms in A, so the plateau onset is uncertain.

**LIVE-04 · Exploratory holdout.** B reversed the order of the blocks. Of 72 rising edges, 44 preceded the stationary series. The detector rejected 22 for unclear takeoff, 19 for truncated indicators, two for other controls and one for an ambiguous sequence. These counts refer to indicator changes, including rapid repeats. All 28 jumps in the stationary series were separable at one location. The shortest gap from landing to the next takeoff was 146 ms. Exact three-second breaks were unnecessary.

The first split decode omitted two frames near time boundaries in B. We corrected the decoder after the initial comparison, restored one eligible jump and left the A fit, event rules and scoring method unchanged. The final decode matched all 3,603 A and 3,590 B presentation timestamps. We checked takeoff, peak and landing frames visually. Physical key times and individual intent labels were unavailable. The groups below use measured HUD intervals. We could see the same outfit and controls, but did not independently verify every equipment stat or camera setting.

| Visible hold | A count | A mean airtime (ms) | B count | B mean airtime ± sample SD (ms) | B range (ms) | B mean screen rise (px) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Under 100 ms | 8 | 549.5 | 10 | 552.3 ± 10.9 | 542–563 | 142.6 |
| 100 to under 300 ms | 13 | 657.4 | 10 | 635.4 ± 49.4 | 583–688 | 171.4 |
| At least 300 ms | 15 | 701.5 | 8 | 697.6 ± 11.1 | 687–708 | 196.0 |

Each entry below gives **MAE / signed bias / maximum absolute error** in milliseconds on B. Positive bias means predicted airtime was too long.

| Group | Constant | Three bands | Capped line |
| --- | ---: | ---: | ---: |
| Short | 134.7 / +134.7 / 145 | 10.3 / −10.3 / 21 | 14.4 / +6.0 / 21 |
| Intermediate | 52.0 / +51.6 / 104 | 31.0 / +14.6 / 63 | 14.6 / +14.6 / 42 |
| Sustained | 10.6 / −10.6 / 21 | 10.4 / +10.4 / 21 | 10.4 / +10.4 / 21 |
| All 28 | 69.7 / +63.5 / 145 | 17.7 / +4.5 / 63 | 13.3 / +10.3 / 42 |

**Interpretation.** Sustained jumps averaged 145.3 ms longer than taps in B. Both hold-dependent models reduced overall MAE by more than one frame and stayed below the 42 ms mean-error allowance in each group. The constant failed for short and intermediate holds. Only 4.4 ms separated the two alternatives overall, below the 21 ms decision threshold. The capped line is a compact working prediction for a running transfer check. Retain the three-band fit and the constant as controls. This evidence does not select an engine formula.

**Screen rise.** On the quarter-scale view, the constant, three bands and capped line had respective MAEs of 24.5, 4.1 and 3.3 px on B. The two hold-dependent fits differed by less than the 3 px decision threshold. A separate descriptive check needed at least six fixed screen positions to cover all B peaks within ±3 px or ±4 px, and four within ±5 px. Three fixed screen positions miss some peaks even at the widest of these tolerances. Camera projection, foot animation and sampling can move this measurement. The number of physical jump heights, obstacle clearance and transfer to running remain open.

## Running jump screen

**LIVE-05 · Coverage only.** We screened all three existing PE-01 window captures using the [running procedure](validation.md#screen-existing-running-footage). The 26,816 frame timestamps matched an independent decode. Rising HUD edges include rapid repeats and do not count successful jumps.

| Recording | Jump cue rises | Isolated cues with forward approach | Timed candidates | Short / intermediate / sustained |
| --- | ---: | ---: | ---: | ---: |
| LIVE-01 pilot | 319 | 15 | 7 | 2 / 5 / 0 |
| LIVE-03 standing A | 51 | 0 | 0 | 0 / 0 / 0 |
| LIVE-04 standing B | 72 | 0 | 0 | 0 / 0 / 0 |

The pilot had six short and nine intermediate cues after the control screen. The foot detector rejected five for unclear takeoff, two for unstable landing and one for an ambiguous sequence. Among the seven timed candidates, the visible cue lasted 77–243 ms. Apparent airtime ranged from 535 to 695 ms with mean 598.1 ms, median 576 ms and sample SD 66.2 ms.

Visual review showed bends in the timed set and star pads in the wider candidate set. Holding forward does not establish straight travel or steady speed. These seven observations predate the stationary fit. We used none for fitting or scoring. Even before checking individual routes, no recording met the five-per-group minimum. Transfer of H4 to running remains unverified.

## Validated

PROBE-01 covers only the tool fixture. The standing-jump comparison measures an association with a visible cue. The four-condition simulator still needs independent gameplay validation.
