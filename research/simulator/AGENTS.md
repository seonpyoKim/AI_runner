# TalesRunner simulator research

Model character movement so an AI agent can practice repeatedly. Compare simulated movement with recorded gameplay under the same conditions. Follow the [repository guidelines](../../AGENTS.md) in this directory.

Use the [quick start](README.md) and [session protocol](docs/validation.md). Update the [evidence ledger](docs/evidence.md) when new measurements become available. Keep raw artifacts and individual trials outside Git. Report synthetic results separately from gameplay validation.

Use [analysis.storage](analysis/storage.py) for research outputs and temporary files, including one-off measurements, REA evidence, FFmpeg output and tests. Read `storage.root` from the Git-ignored `.local/storage.toml`. Stop if the configuration or drive is unavailable. Never redirect writes to another drive.

Keep drive letters and personal paths out of code, tests and documentation. Use relative paths or configuration keys. Check staged changes before committing and the entire outgoing history before pushing for private paths, credentials, settings, recordings and individual measurements.

## Implementation languages

Connect the **Rust** simulator to the **Python** training and evaluation code. Keep the physics and simulation runnable without Python.

## Background research on Reverse Engineer Anything (REA)

This review covers public documentation as of 2027-01-02. At the time of the review, the project had no results from running REA or measuring movement in TalesRunner.

[REA](https://github.com/morluto/rea) connects coding agents like Codex to analysis tools like Ghidra through MCP. It also provides a command-line interface. Assembly and pseudocode can help explain compiled behavior, but they cannot recover the original source and comments. At the time of the review, the [official FAQ](https://rea.tools/faq/) described REA's Ghidra integration on Windows as experimental.

REA assigns each observation an identifier and records the target, tool, result, confidence, and limitations. If a calculation appears in the code, check separately whether it runs during gameplay. See the [evidence guide](https://github.com/morluto/rea/blob/main/docs/rea-guide.md).

The [DX-Ball 1.07 case study](https://rea.tools/showcase/dx-ball/) examined how a brick's horizontal position affects the stereo balance of its impact sound. The original and reimplemented functions returned identical values in 3,205 cases covering integer positions from 0 through 640 at five scales. The [project's test results](https://github.com/N0zoM1z0/dx-ball#progress) distinguish function comparisons from gameplay tests.

[REA's reinforcement learning guide](https://rea.tools/guides/rl-environments/) covers recorded web app interactions and Linux desktop apps. It provides no evidence that REA can automatically reproduce movement physics in Windows games. Use the approach to form hypotheses about individual actions and design comparisons for TalesRunner.

## Recording experiments

Separate observations, hypotheses, and independently verified results. Use REA only on material you are authorized to examine. Cite evidence identifiers for each conclusion and state what remains unverified.

A single jump on level ground is a candidate for the first experiment. Repeat the jump with the same starting conditions and inputs to measure variation in airtime.

| Category | What to record |
| --- | --- |
| Conditions and inputs | Game version, character, equipment, starting speed, recording frame rate, and timestamps for pressing and releasing the jump key |
| Observations | The first frame with the character's feet off the ground, the first frame back in contact, and the elapsed time between them |
| Validation | Predicted and observed airtime on trials held out from model tuning, their difference in milliseconds, and variation across repeated trials |

Validate horizontal distance, double jumps, and jumps during a dash separately, even when airtime matches.
