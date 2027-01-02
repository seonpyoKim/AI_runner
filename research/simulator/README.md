# Movement timing lab

A small Rust simulator for one straight segment and one jump, plus a Python measurement and validation workflow. **The synthetic pipeline passed. Gameplay accuracy remains unverified.** Review [the evidence ledger](docs/evidence.md), [study protocol](docs/methodology.md), [Windows REA toolchain](docs/toolchain.md) and [validation procedure](docs/validation.md).

## Before collecting more footage

1. Use [movement techniques](docs/movement-techniques.md) to distinguish jump holds, second jumps and dash sequences in the visible controls.
2. Check [equipment and stats](docs/equipment-stats.md) for options that change together and examples of more isolated comparisons.
3. Review the [stationary hold results](docs/evidence.md#standing-jump-hold-study) and [reproduction steps](docs/validation.md#separate-h4-standing-jump-comparison). The next [H4 comparison](docs/research-hypotheses.md) checks whether the frozen predictions transfer to steady running. These studies remain separate from the four-condition replay below.
4. For existing game-managed `.rec` files, use the [offline archive analysis](docs/replay-format.md). The reader checks file structure, timing hypotheses and candidate fields. The archived files have no verified jump labels.

## Replay a synthetic experiment

Run the following from `research/simulator` in PowerShell. Rust alone can build and run the simulator.

```powershell
cargo build --release --locked --manifest-path simulator/Cargo.toml
.\simulator\target\release\timing-sim.exe replay fixtures/model.json fixtures/inputs.jsonl
```

The executable takes three median timings in milliseconds. It returns one prediction per JSONL trial on standard output. Every input needs a unique `id` and one of `rest`, `cruise`, `standing_jump` or `running_jump`. Only the last takes `jump_at_ms`, the offset of the first visible airborne frame from segment start. Predictions never read the measured end time or landing.

The library exposes `Simulator::new`, `reset`, `state`, `step` and `replay`. A step advances 1/120 second. A forward command accelerates to a speed cap, release stops immediately and a rising jump edge on the ground starts an airborne timer. Horizontal motion continues during the jump. The model makes no claims about braking or vertical position.

## Configure private storage

The Windows analysis tools use Python 3.11+ and its built-in TOML reader. From `research/simulator`, create the private file once per checkout.

```powershell
New-Item -ItemType Directory -Force -Path .local | Out-Null
if (!(Test-Path -LiteralPath .local/storage.toml)) {
    Copy-Item -LiteralPath storage.example.toml -Destination .local/storage.toml
}
git check-ignore -v .local/storage.toml
```

Edit `.local/storage.toml` and set `storage.root` to the absolute path of a writable directory on your chosen local drive outside the repository. Use single quotes around the path. Keep the [tracked template](storage.example.toml) empty. Run `python -m analysis.storage` to check the selection and print the tools and temporary directories.

All paths below are relative to `storage.root`. Captures use `sessions/`, REA results use `evidence/` and `probe/`, portable tools use `tools/`, and temporary files use `tmp/`. Research writes stop if the configuration is missing, the drive is unavailable or a destination resolves to a different drive. Changing the setting does not move existing data.

## Exercise the complete pipeline

Use Python 3.11+ and FFmpeg with ffprobe, libx264 and FFV1. No pip packages are needed. Build the release executable first.

```powershell
cargo test --locked --manifest-path simulator/Cargo.toml
python -m unittest discover -s analysis -v
python -m analysis.evaluation.demo
```

The demo creates two temporary grayscale signal videos, extracts and classifies events, freezes the A model, scores B and writes `demo/report.html` under `storage.root`. It never opens the game or captures the screen. See the [sample HTML report](reports/synthetic.html).

## Collect live evidence

Follow [the session checklist](docs/validation.md). The player only needs to play solo trials. The analyst starts the bounded capture, configures reference regions from session A, checks the proposed trial windows, freezes A and starts B. Never publish a real session folder.
