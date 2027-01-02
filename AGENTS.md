# Project goal

Use AI to play TalesRunner.

## Language policy

- Write all conversation with the user in Korean, including questions, progress updates, and final replies. Write technical terms and identifiers in English and keep all other prose in Korean.
- Write all project documentation and other written records in English, including research notes, agent instructions, skill descriptions, code comments, and docstrings.
- Write all Git commit messages in English.

## Implementation languages

- Use **Rust** for the simulator and its physics calculations.
- Use **Python** to train and evaluate machine learning models.

## Public repository safeguards

Treat every tracked file and commit as public, including local commits awaiting a push.

- Keep machine-specific paths, drive letters, usernames and hostnames out of code, tests, documentation and commit messages. Use relative paths, configuration keys and placeholder values in tracked examples.
- Keep local settings and credentials outside Git. For new local configuration files, verify exclusion with `git check-ignore` and confirm that `git ls-files` lists no tracked copy.
- Use synthetic fixtures and reviewed, anonymized summaries. Inspect generated reports, logs, screenshots and embedded metadata for private details before staging. Keep raw recordings, individual trials, client files and raw REA output private.
- Before committing, review staged filenames, contents and the commit message for secrets and personal information. Before pushing, review every outgoing commit, including intermediate file versions, messages and author metadata. A later deletion leaves earlier versions in history.
- If private content is found, stop the affected commit or push and report the issue without quoting sensitive values. Get explicit authorization before rewriting history or changing Git identity settings.

## Storage policy

- Read `storage.root` from `research/simulator/.local/storage.toml`. See the [setup instructions](research/simulator/README.md#configure-private-storage). Store recordings, collected data, analysis outputs, training datasets, checkpoints, caches, portable tools and temporary research files under that private root outside Git.
- Validate the requested and resolved destinations against the configured drive. If the setting is missing or invalid, or the drive is unavailable, full or unwritable, stop and report the problem. Never fall back to the user profile, system temporary directory or another drive.
- Apply the same rule to ad hoc scripts, downloads, subprocesses and future tools. Leave existing game installations and game-managed recordings in place as read-only sources. Keep machine-wide settings unchanged.

## Git workflow

- Treat each independently verifiable change as one unit of work. Once the change passes verification, use the [`$commit` skill](.agents/skills/commit/SKILL.md) to commit it locally without asking for approval. Include only changes from that unit of work.
- Use the [`$push` skill](.agents/skills/push/SKILL.md) only when the user explicitly requests a push in the current task. Completing work or receiving a commit request does not authorize a push.
