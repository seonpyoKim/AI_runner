# Project goal

Use AI to play TalesRunner.

## Language policy

- Write all conversation with the user in Korean, including questions, progress updates, and final replies. Write technical terms and identifiers in English and keep all other prose in Korean.
- Write all project documentation and other written records in English, including research notes, agent instructions, skill descriptions, code comments, and docstrings.
- Write all Git commit messages in English.

## Implementation languages

- Use **Rust** for the simulator and its physics calculations.
- Use **Python** to train and evaluate machine learning models.

## Storage policy

- Keep machine-specific paths and drive letters out of tracked code, tests, documentation and commit messages. Use relative paths and configuration keys in examples. Keep local settings in Git-ignored files.
- Read `storage.root` from `research/simulator/.local/storage.toml`. See the [setup instructions](research/simulator/README.md#configure-private-storage). Store recordings, collected data, analysis outputs, training datasets, checkpoints, caches, portable tools and temporary research files under that private root outside Git.
- Validate the requested and resolved destinations against the configured drive. If the setting is missing or invalid, or the drive is unavailable, full or unwritable, stop and report the problem. Never fall back to the user profile, system temporary directory or another drive.
- Apply the same rule to ad hoc scripts, downloads, subprocesses and future tools. Leave existing game installations and game-managed recordings in place as read-only sources. Keep machine-wide settings unchanged.

## Git workflow

- Before a commit, check the staged changes and message for machine-specific paths, credentials, local settings and raw data. Before a push, repeat this review across every outgoing commit, including intermediate file versions and messages. Stop if any private content would be published.
- Treat each independently verifiable change as one unit of work. Once the change passes verification, use the [`$commit` skill](.agents/skills/commit/SKILL.md) to commit it locally without asking for approval. Include only changes from that unit of work.
- Use the [`$push` skill](.agents/skills/push/SKILL.md) only when the user explicitly requests a push in the current task. Completing work or receiving a commit request does not authorize a push.
