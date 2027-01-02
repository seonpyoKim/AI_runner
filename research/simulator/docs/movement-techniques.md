# Movement techniques in TalesRunner

Korean PC service, reviewed 2027-01-02. Start by asking **when the first jump was pressed relative to landing** and **when dash was released relative to the second jump**. Two runs can have the same button order and different outcomes. Record both timings before assigning a technique name.

## Reading the evidence

| Label | What it establishes |
| --- | --- |
| Official | A published binding, instruction or rule. Undated Rhaon guides were checked on the review date. They do not identify the physics of a specific build. |
| Community | A dated player report, demonstration or secondary summary. Treat agreement about an input sequence as stronger evidence than claims about its efficiency. |
| Observed | A local measurement with a stated method and limits in the [evidence ledger](evidence.md). |
| Hypothesis | An explanation or prediction that can fail a specified comparison. |
| Validated | A result that passed an independent check under stated conditions. No gameplay claim here has this status. |

All external effects remain unverified on the installed build identified by PE-01. Video links point to sampled demonstrations and captions. The [2021](https://www.youtube.com/watch?v=jCpK3GkvQIQ), [2024](https://www.youtube.com/watch?v=PZ8tqs7uPbg) and [2026](https://www.youtube.com/watch?v=xe1kc88ufa4) tutorials share a creator. They document changes in advice and count as one source for corroboration. Dates on wiki links refer to the displayed revision.

**Official.** The [controls guide](https://tr.rhaon.co.kr/archive/guide/40) assigns jump to `Left Ctrl`, dash to `Z` and Dash Jump 2 to `Alt` by default. Bindings can change. The [solo guide and its two illustrated sequences](https://tr.rhaon.co.kr/archive/guide/66) distinguish a second jump in midair from the dedicated Dash Jump 2 action. Use action names when comparing recordings.

## Flat ground

### M1 and M2 — First and second jump

| ID | Evidence and conditions | What to check |
| --- | --- | --- |
| M1 | **Community.** A [2026-08-26 player report](https://gall.dcinside.com/mgallery/board/view/?id=taleskingdom&no=454082) connects a longer hold with higher clearance. The [2026 guide at 0:20–0:40](https://www.youtube.com/watch?v=xe1kc88ufa4&t=20s) describes low, medium and high first jumps. | Compare short, intermediate and sustained holds without dash or a second press. Record airtime and clearance separately. Only one source specifies exactly three levels. |
| M2 | **Official.** The controls guide allows two jumps. **Community.** The [2026 guide at 1:05–1:09](https://www.youtube.com/watch?v=xe1kc88ufa4&t=65s) says the second jump's height is insensitive to its hold duration. A [2021-10-12 route guide](https://gall.dcinside.com/board/view/?id=tr&no=2251517) uses delayed second presses to reach a target. | Vary the delay before the second press separately from its duration. A late press changes the starting height. A press after contact starts a new ground jump. Look for renewed ascent between takeoff and landing. |

**Observed, LIVE-02.** In [ten stationary pilot jumps](evidence.md#session-a-pilot), the jump indicator stayed lit for 104–208 ms and apparent airtime ranged from 577 to 716 ms. Longer cues tended to accompany longer airtime. These ranges are unpaired summaries. The pilot had a bend nearby and no independent physical key timestamps or height reference. It motivates testing the constant-duration assumption H2. It cannot resolve three levels, a continuous response or a height formula.

**Observed, LIVE-03 and LIVE-04.** In the [stationary follow-up](evidence.md#standing-jump-hold-study), both a three-band response and a capped line predicted airtime better than a constant. The visible peak varied more than three fixed screen positions could explain within the tested tolerances. M1's clearance claim still needs a ledge test.

### M3 to M6 — Dash sequences

Compare uninterrupted forward motion on a level straight with the same entry speed and gauge state. Include a held-dash run with no jump. In a repeated sequence, distinguish the initial run-up from each subsequent landing.

| ID and action | Sequence and evidence | Observable outcome and failure case |
| --- | --- | --- |
| M3 · Dash jump | **Official.** Build speed with dash, jump, release dash in flight, jump again and reapply dash before landing. **Community.** [2021-05-20 glossary](https://gall.dcinside.com/board/view/?id=tr&no=1937387) and [2026 demonstration at 1:49](https://www.youtube.com/watch?v=xe1kc88ufa4&t=109s). | Look for sustained speed across landings with less net gauge loss than holding dash. The official illustration releases dash after takeoff. The video releases it near the second press. Record the offset and watch for a speed break or excess gauge loss. |
| M4 · Jump dash | **Community.** Jump first, briefly apply dash, then jump again. A [2016-02-24 guide](https://gall.dcinside.com/board/view/?id=tr&no=9094) stresses minimal ground time. The [2021 tutorial at 0:29–0:43](https://www.youtube.com/watch?v=jCpK3GkvQIQ&t=29s) describes starting at contact. | Reported to save gauge, sometimes with a speed penalty. Check repeated fixed-distance splits. Record acceleration and propulsion. A visible jump without maintained speed is a separate outcome. |
| M5 · Pre-input jump dash | **Community.** During descent, cue the next jump before contact, follow with dash near contact and release dash at the next second jump. See [2025-08-18 timing practice](https://enter.dcinside.com/mgallery/board/view/?id=taleskingdom&no=191016) and [2026 demonstration at 5:04](https://www.youtube.com/watch?v=xe1kc88ufa4&t=304s). | The [2026 guide at 4:26](https://www.youtube.com/watch?v=xe1kc88ufa4&t=266s) claims full speed can persist. Test against M3 and M4 separately. Record late dash, missed takeoff and speed loss. A cue before contact alone cannot establish internal input buffering. |
| M6 · Dash Jump 2 | **Official.** Accelerate, activate the dedicated action, use ordinary jump in midair and repeat the dedicated action after landing. The solo guide describes a small gauge charge at activation. **Community.** [2024 demonstration at 1:02](https://www.youtube.com/watch?v=PZ8tqs7uPbg&t=62s) and the 2021 route guide above. | Players describe slower travel and easier high ledges. Check flat splits separately from ledge clearance. Compare gauge change at activation, during flight and over repeated cycles. Exclude a held ordinary dash from the activation-only comparison. |

**Two disagreements matter.** The speed cost described for M4 may depend on input phase or equipment. The [2021 tutorial at 0:54](https://www.youtube.com/watch?v=jCpK3GkvQIQ&t=54s) also describes M6 as expensive. A small cost per activation can coexist with high total cost over many cycles. Record cycle count, elapsed time and remaining gauge over the same distance before ranking techniques.

### M7 and M8 — Rhythm and gauge

- **M7 · Short and long cycles, Community.** A [2008-02-28 comparison](https://www.ggemguide.com/guides/online/3025/) distinguishes rhythms by second-jump timing. The [2026 examples at 2:39–3:15](https://www.youtube.com/watch?v=xe1kc88ufa4&t=159s) distinguish short cycles with brief dash use, low long cycles with a delayed second press and high long cycles with a second press near the apex. Names have shifted. Record first hold, second-press delay, dash overlap and ground time. Watch for touching down before the intended second press.
- **M8 · Depletion and recovery, Community.** The [2026 gauge comparison at 1:39](https://www.youtube.com/watch?v=xe1kc88ufa4&t=99s) suggests the blue display includes a warning reserve. The [system summary, 2026-12-12](https://namu.moe/w/%ED%85%8C%EC%9D%BC%EC%A6%88%EB%9F%B0%EB%84%88/%EC%8B%9C%EC%8A%A4%ED%85%9C) distinguishes a warning, slowing, exhaustion and automatic recovery, possibly affected by rank. Time these events separately. Track gauge color and capacity. Net loss includes recovery. A [2024 slide example at 4:46](https://www.youtube.com/watch?v=PZ8tqs7uPbg&t=286s) suggests a terrain-specific interruption of exhaustion. Keep it out of flat trials.

## Follow-up observations

All entries below are **Community** leads. Each needs its own route and comparison. Keep them outside the [flat-ground protocol](methodology.md).

| ID | Reported action or symptom | Comparison and confounders |
| --- | --- | --- |
| M9 · Landing dash | Time dash near impact after a qualifying fall or launch. A miss may cause a stumble. See [player terminology, 2026-12-22](https://www.namu.moe/w/%ED%85%8C%EC%9D%BC%EC%A6%88%EB%9F%B0%EB%84%88/%EC%9A%A9%EC%96%B4) and [Super Jump map description, Official](https://tr.rhaon.co.kr/archive/guide/86). | Match the drop. Separate the range of successful input times from the duration of the speed benefit. Keep ordinary flat landings separate. |
| M10 · Missed jump and dash brake | At an edge, a visible jump cue may yield no takeoff. A [2020-09-15 guide](https://gall.dcinside.com/board/view/?id=tr&no=1333739) puts jump before releasing direction. The [2024 demonstration at 1:26](https://www.youtube.com/watch?v=PZ8tqs7uPbg&t=86s) releases direction first. A [2024-03-28 post](https://gall.dcinside.com/mgallery/board/view/?id=taleskingdom&no=26204) reports a patch and continued motion during braking. | Compare both orders with uninterrupted forward input at one edge. Mark brake motion, takeoff, fall and exit speed. Check the simulator's immediate-stop assumption separately on level ground. |
| M11 · Direct climb and bounce | The [2024 stair example at 1:58](https://www.youtube.com/watch?v=PZ8tqs7uPbg&t=118s) uses a long first hold to clear a ledge. A [2026-12-16 issue summary](https://m.namu.moe/w/%ED%85%8C%EC%9D%BC%EC%A6%88%EB%9F%B0%EB%84%88/%EB%AC%B8%EC%A0%9C%EC%A0%90) describes unintended lift at a step. | Compare adjacent flat and stepped approaches. Flag lift without a visible cue. Check access to a second jump, contact animation and character before inferring extra jump height. |
| M12 · Super Jump acceleration | Change facing near the apex and use landing dash while turning. See [2019-07-25 analysis](https://gall.dcinside.com/board/view/?id=tr&no=764581) and a [2022-12-05 run with key display](https://www.youtube.com/watch?v=lRylD3IAs5g&t=9s). | Compare with a normal landing dash on the same pad at fixed Control. Measure exit split and direction error. A shorter path can mimic acceleration. |
| M13 · Cornering and direction release | A [2026-07-06 setup guide](https://gall.dcinside.com/mgallery/board/view/?id=taleskingdom&no=414607) describes different turning preferences. The [2024 brake post](https://gall.dcinside.com/mgallery/board/view/?id=taleskingdom&no=26204) reports drift on release. | Hold entry speed and route fixed. Compare held direction with brief release. Track line, overshoot and split across Control levels. |
| M14 · Moving ground and landing position | The [2024 moving-platform example at 9:05](https://www.youtube.com/watch?v=PZ8tqs7uPbg&t=545s) shows dash on a forward-moving surface. A [drop at 9:30](https://www.youtube.com/watch?v=PZ8tqs7uPbg&t=570s) uses a dash cue at departure. | Compare stationary and moving platforms at matched phase. On a fixed drop, vary the departure cue. Compare landing markers and misses. Neither example establishes a velocity equation. |
