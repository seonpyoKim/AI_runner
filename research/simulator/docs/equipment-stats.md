# Equipment and movement stats

Korean PC service, reviewed 2027-01-02. **Record what the character actually has equipped, what the game displays after equipping it and what changes on the track.** An item bonus, a limit on a stat and an observed time are three different quantities. Grade alone cannot predict the outcome.

Use the [evidence labels](movement-techniques.md#reading-the-evidence). Undated official pages and the community catalogue were consulted on the review date. Wiki dates identify revisions. No conversion from points or percentages to motion has been validated on [PE-01](evidence.md).

## Reconstruct the active setup

| ID | Source and scope | What to record before comparing runs |
| --- | --- | --- |
| E1 · Character | **Official.** [My Room](https://tr.rhaon.co.kr/archive/guide/81) distinguishes random redistribution from a selectable allocation of 15 points with 1–6 per stat. | Character, variant and actual base distribution. The selectable allocation limits apply before gear. Do not assume the same character always starts with identical stats. |
| E2 · Gear | **Official.** [My Room](https://tr.rhaon.co.kr/archive/guide/81) distinguishes character gear, eligible avatar items when avatar mode is on, and cosmetic costumes. [Alchemy](https://tr.rhaon.co.kr/archive/guide/84) allows grade upgrades for crafted outfits. | Slot, layer, enabled state, item variant, grade, enhancement, pet, set membership and active bonus. Record purely visual changes too. Shoes, effects and character motion can change the frames used to detect contact. |
| E3 · Stat points | **Official.** The [2023-07-05 announcement](https://newsroom.smilegate.com/bbs/board.php?bo_table=news&wr_id=1436) describes the replacement of gems. The [stat guide](https://tr.rhaon.co.kr/archive/guide/63) lists 31 base SP, three fixed presets and seven customizable slots. | Active preset and levels, particularly Running. Keep SP separate from character redistribution. A [2022-08-08 propulsion build](https://gall.dcinside.com/board/view/?id=tr&no=2654011) is historical evidence about player priorities. Its gem recipe predates this change. |
| E4 · Mode | **Official.** The [channel guide](https://tr.rhaon.co.kr/archive/guide/85) describes a minimum of 12 for the beginner channel with a rank caveat. [Solo practice](https://tr.rhaon.co.kr/archive/guide/66) is a different mode. | Channel, mode, map, rule overrides, temporary effects, guild bonuses and visible totals. Never transfer a channel adjustment to solo without evidence. Mark undisclosed adjustments unknown. |

## What the numbers might change

These are **Community** interpretations for designing comparisons. The [stat reference, 2026-11-02](https://namu.moe/w/%ED%85%8C%EC%9D%BC%EC%A6%88%EB%9F%B0%EB%84%88/%EC%8A%A4%ED%83%AF), [2025-07-07 setup guide](https://gall.dcinside.com/board/view/?id=tr&no=3152605) and [2026-07-06 player guide](https://gall.dcinside.com/mgallery/board/view/?id=taleskingdom&no=414607) distinguish these options. Confidence is highest in the distinction between labels. Stacking, saturation and exact effects remain open.

| ID | Option | Candidate effect and discriminating measurement |
| --- | --- | --- |
| E5 | Top Speed and its maximum | Compare a flying start without dash at two displayed speeds. Raising a ceiling alone may leave the effective stat unchanged. Check both the value and its ceiling. |
| E6 | Acceleration and its maximum | Time successive portions of a start from rest and a transition into dash. Match cruising speed. A gap that grows mostly early suggests a different ramp. |
| E7 | Strength and Control | Strength is associated with collision outcomes. Control is associated with turning response. Keep both fixed for straight runs. Check steering, corner line and overshoot in separate runs. |
| E8 | Dash top speed increase | Compare steady dashed splits separately from ordinary cruise. A percentage shown for dash may have no effect during an undashed run. |
| E9 | Propulsion | Players associate this with reaching dash speed and recovering it after a short dash input. Compare early splits, speed breaks and steady splits at fixed Acceleration and dash speed bonus. |
| E10 | Maximum dash gauge, recovery and exhaustion | Capacity can increase running time without changing speed or consumption rate. Measure time to warning, net change over a segment, recovery after release and any loss of control separately. |
| E11 | Landing dash success window and duration | One may change how early or late a cue can succeed. The other may change how long a successful boost lasts. Compare success versus offset and duration conditional on success on the same drop. |

**Limits need a separate check.** The stat reference describes a usual base limit of 15, equipment extending Top Speed to 17 and Acceleration to 16, and a 10% dash speed limit. During review the [community calculator](https://tr-collection.pages.dev/setting) displayed +12% dash speed in a rage-avoidance setup. A displayed sum can exceed a proposed limit. Only matched runs on either side of that limit could test whether the extra points matter.

## Representative comparisons

**Community catalogue, 2027-01-02.** The following tables transcribe selected movement options from [TR Collection Book](https://tr-collection.pages.dev/). Use the collection tab, enable stat display and inspect each variant's tooltip. Names below are English translations. Numbers in parentheses are catalogue icon identifiers for locating ambiguous entries, with no implied correspondence to client IDs. A dash means the option was absent from the inspected tooltip. Values are item contributions before any cap, set bonus or mode rule.

### E12 — Same shoe family, different grades

| Shoe | Grade and reference | Top Speed | Acceleration | Landing dash window bonus |
| --- | --- | ---: | ---: | --- |
| Skyway Shoes A | Rare (2121) | +3 | +2 | — |
| Skyway Shoes S | Unique (2120) | +3 | +3 | — |
| New School Shoes A | Rare (2345) | +4 | +1 | — |
| New School Shoes S | Unique (2344) | +5 | +1 | — |
| Cleric Boots A | Rare (3426) | +2 | +3 | — |
| Cleric Boots S | Unique (3427) | +2 | +4 | Listed, amount unknown |
| Mystic Dial Step | Prestige (10436) | +4 | +3 | Listed, amount unknown |

Skyway changes Acceleration while New School changes Top Speed. Both pairs also change rage or reward bonuses. Compare on a level straight without rage, with no change in active sets and enough headroom for the displayed stat to move. Cleric also changes landing eligibility. Mystic Dial Step adds a **Top Speed maximum of +1** and **landing dash duration of +1.0** in addition to the table entries. The catalogue does not establish a universal A-to-S formula or a current upgrade path for every item.

### E13 — Booster tradeoffs

| Booster | Grade and reference | Top Speed | Acceleration | Dash top speed | Propulsion | Gauge capacity |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| Sealed Industria | Legendary (6538) | — | +1 | +3% | +10% | — |
| Industria | Mythology (6537) | +1 | +1 | +5% | +30% | — |
| Overflowing Sea Chart | Mythology (8590) | +1 | +1 | +5% | +20% | +10% |
| Dr. Hell Booster | Rare (3037) | — | — | — | +30% | — |

The [official 2021-07-21 release](https://newsroom.smilegate.com/bbs/board.php?bo_table=news&wr_id=868) establishes the two Industria variants and their event relationship. The numbers above come from the catalogue. The [2024-12-04 player guide](https://gall.dcinside.com/mgallery/board/view/?id=taleskingdom&no=105782) corroborates the Industria dash and propulsion figures. The [2026-08-01 alchemy reference](https://m.namu.moe/w/%ED%85%8C%EC%9D%BC%EC%A6%88%EB%9F%B0%EB%84%88/%EC%97%B0%EA%B8%88) lists the Sea Chart tradeoff.

Changing from sealed to regular Industria moves three columns. Changing from Industria to Sea Chart trades propulsion for capacity. Neither isolates propulsion. A better candidate is an empty booster slot versus Dr. Hell on a solo straight without attack items. Its other listed bonuses concern item defense and rewards. Prefer varying only the propulsion SP level if the displayed totals allow it.

**How strong is the propulsion claim?** The 2024 guide treats propulsion as essential for jump dash. The [2021 tutorial at 0:29](https://www.youtube.com/watch?v=jCpK3GkvQIQ&t=29s) recommends Acceleration 15 and at least 10% propulsion for speed. The [2026 demonstration at 5:04](https://www.youtube.com/watch?v=xe1kc88ufa4&t=304s) emphasizes input phase. These are tips, with no established minimum. Check whether the action occurs, whether speed persists and whether gauge use improves as three distinct outcomes.

### E14 — Set activation

In the [calculator](https://tr-collection.pages.dev/setting), select Running, rage avoidance and all items. On the review date its Completed Darkness group marked the mask (490), scarf (213), pet (214) and cloak (9096). The [2026-12-16 tool description](https://gall.dcinside.com/mgallery/board/view/?id=taleskingdom&no=504156&page=1) explains how to inspect a set. This is a single community tool's prediction. Check the active set in the game before using the comparison.

| Configuration | Listed direct contributions | Group effect to check |
| --- | --- | --- |
| Mask, pet and cloak | Mask gives +1 Acceleration. Pet gives +2 Acceleration, +2 Strength and +1 Control. Cloak gives +1 Top Speed, +1 to both speed and acceleration limits, +15% gauge and +1.0 landing dash duration. | Record the actual partial-set display. A partial bonus is unknown. |
| Same three plus scarf | The scarf lists no direct increase to the four basic movement stats. | The calculator shows +1 each to Top Speed, Acceleration, Strength and Control for the group, alongside rage effects. Count a group bonus once, even if every component tooltip repeats it. |

Compare with a previously empty neck slot and no other changed effects. A capped stat can conceal a set bonus. Record raw options, the active group line and final values separately. Never infer a single stat's causal effect from a swap that moves multiple values.

## Character and measurement controls

The [2021-10-12 route post](https://gall.dcinside.com/board/view/?id=tr&no=2251517) attributes some ledge successes to character choice. A [2026-12-09 discussion](https://gall.dcinside.com/mgallery/board/view/?id=taleskingdom&no=500530&page=3) questions whether perceived height differences are real. Both are **Community** reports. No character-specific jump coefficient follows from them. Compare identical displayed stats, route and hold timing. Check shadows, footwear, animation phase and clearance against a fixed obstacle before interpreting differences in apparent airtime.
