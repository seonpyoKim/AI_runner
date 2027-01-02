# Movement timing lab

A small Rust simulator for one straight segment and one jump, plus a Python measurement and validation workflow. **The synthetic pipeline passed. Gameplay accuracy remains unverified.** Review [the evidence ledger](docs/evidence.md), [study protocol](docs/methodology.md), [Windows REA toolchain](docs/toolchain.md) and [validation procedure](docs/validation.md).

## Replay a synthetic experiment

Run the following from `research/simulator` in PowerShell. Rust alone can build and run the simulator.

```powershell
cargo build --release --locked --manifest-path simulator/Cargo.toml
.\simulator\target\release\timing-sim.exe replay fixtures/model.json fixtures/inputs.jsonl
```

The executable takes three median timings in milliseconds. It returns one prediction per JSONL trial on standard output. Every input needs a unique `id` and one of `rest`, `cruise`, `standing_jump` or `running_jump`. Only the last takes `jump_at_ms`, the offset of the first visible airborne frame from segment start. Predictions never read the measured end time or landing.

The library exposes `Simulator::new`, `reset`, `state`, `step` and `replay`. A step advances 1/120 second. A forward command accelerates to a speed cap, release stops immediately and a rising jump edge on the ground starts an airborne timer. Horizontal motion continues during the jump. The model makes no claims about braking or vertical position.

## Exercise the complete pipeline

Use Python 3.11+ and FFmpeg with ffprobe, libx264 and FFV1. No pip packages are needed. Build the release executable first.

```powershell
cargo test --locked --manifest-path simulator/Cargo.toml
python -m unittest discover -s analysis -v
python -m analysis.evaluation.demo
```

The demo creates two temporary grayscale signal videos, extracts and classifies events, freezes the A model, scores B and writes `.local/demo/report.html`. It never opens the game or captures the screen. See the [sample HTML report](reports/synthetic.html).

## Collect live evidence

Follow [the session checklist](docs/validation.md). The player only needs to play solo trials. The analyst starts the bounded capture, configures reference regions from session A, checks the proposed trial windows, freezes A and starts B. Keep recordings and individual measurements under `%LOCALAPPDATA%\AI_runner\sessions`. Never publish a real session folder.
