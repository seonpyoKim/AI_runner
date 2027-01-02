---
name: push
description: Push existing commits on the target branch only when the user explicitly requests a push in the current task.
---

# Push on request

1. Confirm that the current request explicitly asks for a push. A previous request or a discussion of push settings does not authorize a push.
2. Check the current branch and upstream with `git status --short --branch` and `git branch -vv`. Use the user's specified target or, if none was given, the current branch's upstream. Ask if the target is unclear.
3. Review the outgoing commits. Push only the target branch with `git push <remote> <local-branch>:refs/heads/<target-branch>`. Leave uncommitted changes untouched. If the push is rejected, do not retry with a force push.
4. Report the outcome, target branch, and commit hash in the user's conversation language.
