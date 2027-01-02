# Project goal

Use AI to play TalesRunner.

## Language policy

- Write all conversation with the user in Korean, including questions, progress updates, and final replies. Write technical terms and identifiers in English and keep all other prose in Korean.
- Write all project documentation and other written records in English, including research notes, agent instructions, skill descriptions, code comments, and docstrings.
- Write all Git commit messages in English.

## Implementation languages

- Use **Rust** for the simulator and its physics calculations.
- Use **Python** to train and evaluate machine learning models.

## Git workflow

- Treat each independently verifiable change as one unit of work. Once the change passes verification, use the [`$commit` skill](.agents/skills/commit/SKILL.md) to commit it locally without asking for approval. Include only changes from that unit of work.
- Use the [`$push` skill](.agents/skills/push/SKILL.md) only when the user explicitly requests a push in the current task. Completing work or receiving a commit request does not authorize a push.
