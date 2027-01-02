---
name: commit
description: Verify and automatically commit only the relevant local changes when a unit of work is complete or the user requests a commit.
---

# Commit a unit of work

1. Compare `git status --short`, `git diff`, and `git diff --cached` before and after the work. Preserve pre-existing changes and their staging state.
2. Run the checks appropriate for the change and resolve failures before committing. Skip the commit if the work is incomplete or nothing changed.
3. Stage only the relevant paths with `git add -- <paths>`. Select individual hunks when a file contains unrelated edits. If other work is already staged, use `git commit --only` only when each selected file belongs entirely to this task. Use a temporary index if needed to isolate partial changes.
4. Review the intended changes and run `git diff --cached --check`. Create a local commit without asking for approval. Summarize the change in a single line in English.
5. Verify the result with `git log -1 --oneline` and `git status --short`. Report the commit hash in the user's conversation language. Never push as part of this skill.
