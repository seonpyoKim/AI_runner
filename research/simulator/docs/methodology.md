# Movement timing protocol

Study one character on a flat straight in the [Speed training map](https://tr.rhaon.co.kr/archive/guide/86) in [solo mode](https://tr.rhaon.co.kr/archive/guide/66). The first endpoint is elapsed time. An airborne interval cannot identify both gravity and launch speed. Screen distances do not establish world coordinates.

## Evidence and storage

- Assign an evidence ID to each observation. Record source, build fingerprint, method, limitations and confidence. Keep observations, hypotheses and independently validated results distinct.
- Work offline on authorized files with read-only tools. Leave unsupported or protected material unresolved. Do not modify the client, inspect a running process, inject input or interact with the service automatically.
- Keep executables, REA output, recordings, names, per-trial observations, predictions and temporary data under the [private storage root](../README.md#configure-private-storage) outside Git. Share only original tools, artificial fixtures and reviewed aggregate results.
- Treat legacy VR files as exploratory data. Confirm any candidate fields against the official replay display and a known timed movement before using them. Never infer a client build from a modification date.

## Session design

Use separate 5–10 minute sessions A (calibration) and B (holdout). Fix the executable SHA-256, character, equipment, stats, camera, graphics, route, key bindings and visible reference lines. Let the countdown finish before moving. Exclude boosts, dashes, turns, collisions, slopes and extra jumps. Record a reason for every exclusion.

Choose two visible lines one repeatable segment apart. Use the same start line for rest and full-speed starts. Cross the start line after a long run-up for full speed. Collect at least five usable trials per condition in each session.

| Condition | Start | Endpoint |
| --- | --- | --- |
| Rest run | First visible forward motion from rest at the start line | Finish line crossing |
| Cruise | Start line crossing at stable speed | Finish line crossing |
| Standing jump | First frame with both feet clear | First ground contact |
| Running jump | Start line crossing at stable speed, jump once inside segment | Finish line crossing and separate airborne interval |

Use presentation timestamps. Record physical press and release times only when independently available. Otherwise mark them unknown and align to visible motion once. Count a running jump only when both contact events lie within the segment. Do not time-warp or align to the observed finish.

## Interpretation

Freeze the model and criteria after A. Keep B hidden until then. Report per-condition mean, sample standard deviation, maximum absolute error and mean absolute error in milliseconds. Require one takeoff and landing per jump and none on plain runs. Allow the greater of two observed frame intervals and 33 ms for airtime, or two intervals and 3% of mean observed duration for traversal. Insufficient observations or timing precision leave the endpoint unverified. Use a new holdout after tuning. Recalibrate after a build or condition change.

The model uses normalized distance and 120 integration steps per second. Neither the distance unit nor the update rate is a claim about the game. Test physical distance, jump height, input latency, double jumps and dash behavior separately.
