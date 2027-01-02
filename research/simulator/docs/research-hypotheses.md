# Which movement claims to test first

Korean PC service, 2027-01-02. **Start with one jump, one character and one unchanged setup.** If changing the first hold alone shifts airtime, an uncontrolled mix of holds could make running, gear or character changes appear to cause the difference.

H4–H8 are **Hypothesis** entries. Their sources and limitations are indexed by M in [movement techniques](movement-techniques.md) and E in [equipment and stats](equipment-stats.md). [H1–H3](evidence.md#hypotheses-to-test) remain the current simulator assumptions. The [pilot](evidence.md#session-a-pilot) informed these questions and stays out of fitting and scoring.

## 1. H4 — Does the first hold predict airtime?

**Progress.** In [LIVE-03 and LIVE-04](evidence.md#standing-jump-hold-study), visible hold duration improved stationary airtime prediction on fresh footage. The difference between the three-band and capped-line models was below one frame. Individual intent labels were unavailable. Keep the stationary fits fixed for a separate steady-running comparison. Collect additional holds near the cuts and between 208 and 395 ms to locate the possible plateau in a new stationary study.

**Running coverage.** [LIVE-05](evidence.md#running-jump-screen) found no sustained running cue eligible for timing. The timed pilot observations cannot serve as an independent test of the stationary fit.

**Basis.** M1, LIVE-02 and H2. The 139 ms spread between the pilot extremes means any single constant misses at least one of them by at least 69.5 ms. That bound concerns maximum error. It says nothing about passing the mean-error test or what caused the spread.

1. On a flat, unobstructed part of Speed in solo practice, alternate short taps, intermediate holds and sustained holds from rest. Fix the build, loadout, camera and location. No dash, extra press or movement. Get at least five usable attempts per intended hold in each of two fresh sessions. Repeat in a separate steady-running block after the stationary comparison.
2. Record the player's intended hold separately from the HUD on/off interval. Mark takeoff and landing independently from foot contact, using frame presentation timestamps. Leave physical press and release unknown. If the indicator turns off at landing or is still lit, the full interval is unsuitable as an input to an airtime prediction. Keep the intended category and flag the timing limitation.
3. In session A compare a common median with a median per intended hold. For trials with reliable HUD durations, separately compare a constant, a three-band response and a continuous response that rises and can level off. Use the same trials for all three. Choose any boundaries on A only and sample around them. Three instructions alone cannot establish three game states. Keep the A standing fit fixed for the running transfer check.
4. In B report per-hold error and signed bias for stationary and running jumps separately. Favor a hold-dependent explanation only if it improves prediction on fresh trials beyond timing resolution. If multiple forms fit equally well, retain the simpler description and leave the number of levels open.

Measure **clearance** in a separate fixed-ledge comparison with matched approach. The video claims concern height. Airtime alone cannot verify them. Keep an obstacle touch, a clean clearance and a miss distinct.

## 2. H5 — Can speed and acceleration be separated?

**Basis.** E1–E8, E12 and H1. Use the same start, intermediate landmark and finish on a level straight. Compare successive split times from rest and after a long run-up. Repeat with no dash first. Use separate blocks for a transition to dash and for steady dash.

| Change one displayed value | Expected pattern | What would challenge it |
| --- | --- | --- |
| Top Speed, e.g. New School A versus S | Faster steady traversal, including the flying start | Only the early split changes |
| Acceleration, e.g. Skyway A versus S | Less time in the initial split, similar steady splits | A persistent difference after a matched long run-up |
| Dash speed bonus at fixed Top Speed | Faster steady dash with similar ordinary cruise | Similar change without dash, or no detectable change below the suspected cap |

Verify the intended stat actually changes after caps, sets and mode adjustments. A swap with identical final values tests saturation or measurement sensitivity. It cannot estimate time per stat point. Retain each setup's own calibration and holdout. An intermediate split offers a check on the ramp shape independent of the total segment time.

## 3. H6 — What does a second press change?

**Basis.** M2, M7 and H3. Start with the same first hold and entry speed. Compare one jump against two presses. Vary the second press during ascent, near the first apex and during descent while fixing its hold. Then fix the delay and vary only the second hold.

Record the gap between press cues, renewed ascent, total time from first takeoff to final contact, landing marker and segment time. A double jump can have one airborne interval. Require a visible second cue and independent evidence of renewed lift before labeling it successful. Keep missed inputs and separate ground jumps in the attempt count. If the camera hides the apex, use elapsed time bins fixed from A and leave phase unknown. A reproducible difference in clearance at matched delay and approach would challenge the reported height invariance. Equal clearance of a single ledge only sets a lower bound.

## 4. H7 — Which dash sequence saves gauge at comparable speed?

**Basis.** M3–M8 and E8–E10. Compare held dash without jumping, dash jump, contact-first jump dash, pre-input jump dash and the dedicated Dash Jump 2. Match character, approach speed, starting gauge, route and run-up. Separate the first activation from later cycles. Exclude pads, slopes, grass and pickups from the straight.

| Record per cycle | Interpretation |
| --- | --- |
| First jump cue minus preceding contact time | Negative means the cue preceded visible contact. If frame brackets overlap, leave the order unresolved. The opening cycle may have no previous landing. |
| Dash on and off relative to both jump cues and landing | Distinguish order, time held in flight and reactivation. Mark the dedicated key separately. A cue and an accepted action can differ. |
| Fixed-distance splits, cycle count, takeoffs, missed jumps and speed breaks | Test whether a saving survives at similar pace. Report failures across all attempts as well as results for successful cycles. |
| Gauge before activation, after activation, before landing and at the finish | Compare net loss over equal distance and per cycle at the same capacity. Separate warning, exhaustion and recovery. Use only a readable scale within the same gauge layer. |

If pre-input saves gauge only by slowing traversal, the equal-speed claim fails. If Dash Jump 2 shows a discrete initial loss, check for further decline during flight with ordinary dash released. A stable display alone cannot exclude simultaneous drain and recovery.

## 5. H8 — Does propulsion change jump dash performance?

**Basis.** M4–M5, E3, E9 and E13–E14. Cross two propulsion settings with ordinary dash jump and both jump-dash timings. Prefer changing only propulsion SP. Use the empty-slot versus Dr. Hell comparison only if other movement stats and set effects match. Include a zero-propulsion condition when available to test claims of necessity.

Compare the change from low to high propulsion in each technique's speed breaks, early splits, success rate and net gauge loss. Compare those changes with ordinary dash jump. If all techniques improve alike, the result supports a general dash effect. If a jump dash succeeds at verified zero propulsion, a strict prerequisite is doubtful. Keep capacity changes in a separate experiment with time to warning under sustained dash. Log any unavoidable combination as a loadout comparison.

## Evidence required before changing the simulator

- Follow the [session protocol](methodology.md). Use manual solo play, passive window recordings and the configured private storage. Keep per-attempt settings, timing, exclusions and failures outside Git. Publish reviewed aggregates only.
- For each comparison balance the order of conditions, require five usable trials per condition in both A and B as a minimum, and record every attempt. Freeze the candidate, controls, event definitions and decision thresholds before recording B. Use a new holdout after changes. Keep uncertain cue order and unreadable gauges unresolved.
- Preserve the [baseline timing checks](validation.md). For each eligible group require correct event counts and mean absolute error within the greater of two median frame intervals and 33 ms for airtime, or two intervals and 3% of mean traversal time for splits. Also report sample size, mean, sample standard deviation and maximum absolute error. These are prediction tolerances. They do not establish causation or define a meaningful change in gauge.
- The current [replay](../simulator/src/lib.rs) and [evaluator](../analysis/evaluation/__init__.py) support only rest, cruise, standing jump and running jump. The [pilot detector](../analysis/measurements/standing.py) estimates a visible hold for one camera and outfit. Keep new timings and gauge observations in separate exploratory notes. Do not pass extra fields to replay, relabel double jumps as single jumps or use observed landing and finish times as inputs.
- Keep M9–M14 for dedicated route studies. For landing dash (M9), vary the success window and boost duration options (E11) separately. Compare the fraction of successful attempts at each cue offset, then time only successful boosts. Require repeatable event definitions and independent checks for clearance, gauge and technique success before promoting any of them to **Validated**.
