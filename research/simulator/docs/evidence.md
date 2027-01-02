# Evidence ledger · 2027-01-02

## Observed

**VR-01 · Local archive.** Run `python -m analysis.inventory` from the research directory. All 88 files have distinct SHA-256 values and 2024 modification dates. Filename substrings suggest 25 Speed candidates. Exactly 12 match the plain map name followed by 13 digits. These 12 share a little-endian value of 5001 at byte 4. This is a high-confidence grouping observation, an unconfirmed map identifier and no proof of track geometry.

**VR-02 · Unknown timing.** The unsigned little-endian word at byte 36 correlates with file length across 88 samples (Pearson r = 0.996). This observation alone cannot distinguish duration, a count or a size. No timestamps, physical inputs, coordinates or current-build equivalence have been established. Do not use these files for calibration or holdout scoring. Compare plain-map samples with their displayed completion times in the official VR viewer before assigning units.

**PE-01 · Installed build.** Windows x64 trgame.exe, FileVersion 1.1.382.1, SHA-256 `9d1352d3b77d01cf39146f93f936478e4f3a065cac475db21915f173cc4bc834`. This identifies the local file only. [PROBE-01](toolchain.md) passed before inspection.

**PE-02 · Offline string inventory.** With the game closed, run `python -m analysis.inventory --labels`. REA 7.2.0 inspected 24 consecutive windows up to 2 MiB each with minimum length six, UTF-8 and UTF-16LE. Counts include repeated matches and unrelated systems. Boundary splits can omit matches. The four windows with hits have these unique local evidence ID prefixes. The command prints full IDs in file order.

| Evidence prefix | jump | gravity | accel | velocity | timestep | .rec | replay |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| ev_c93db2f5c725 | 104 | 18 | 10 | 17 | 0 | 1 | 0 |
| ev_d6d7f8189f70 | 133 | 37 | 39 | 82 | 0 | 0 | 4 |
| ev_9aa070080e3e | 3 | 3 | 1 | 2 | 1 | 0 | 0 |
| ev_bda495c5843b | 63 | 11 | 3 | 6 | 0 | 0 | 0 |

## Hypotheses to test

| ID | Timing hypothesis | Independent check |
| --- | --- | --- |
| H1 | Constant forward acceleration followed by a speed cap approximates a start. | Compare rest and cruise times over the same segment. Test an extra intermediate line before claiming the acceleration curve. |
| H2 | One airborne duration fits standing and running jumps. | Compare the two holdout groups separately. |
| H3 | A jump preserves full-speed horizontal motion. | Compare running-jump traversals against predictions calibrated on plain cruise runs. |

These are deliberately simple model assumptions. PE-02 cannot identify a live code path, a time step, units or constants. No client code or artwork is used in the model.

See [H4–H8 and the proposed comparisons](research-hypotheses.md) for alternatives motivated by player reports, equipment options and LIVE-02. H2 remains the constant-duration baseline. No new gameplay result is implied by this review.

## Session A pilot

**LIVE-01 · Observed.** A user-stopped window capture on 2027-01-02 yielded 399.843 seconds of decodable 1920 × 1080 video with 19,623 distinct presentation timestamps. The post-capture executable hash matched PE-01. The final recording was remuxed without re-encoding after the early stop. No raw footage or per-trial identifiers are published.

**LIVE-02 · Exploratory.** Ten stationary single jumps at one location yielded a median apparent airtime of 614.5 ms, mean 632.0 ms, sample SD 47.5 ms and range 577–716 ms. The HUD jump indicator remained lit for 104–208 ms. Longer displayed holds tended to accompany longer airborne intervals in this sample. Physical input times, causality and transfer to straight running remain unknown. The stationary location was near a bend. No matched set of reference-line crossings has been verified.

The local pilot uses a camera-specific dark footwear threshold with visual review of the frames bracketing departure and return. The HUD cue selects candidate events. Keep the pilot outside formal calibration and holdout scoring.

## Validated

PROBE-01 covers only the tool fixture. Gameplay validation is pending fresh independent sessions.
