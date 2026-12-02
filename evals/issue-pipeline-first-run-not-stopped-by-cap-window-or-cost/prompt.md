---
description: "AR-581: a stage's first run is not stopped by the round cap (6/6), a closed push window or a cost notice; a coordinator that lost cost-notice.md in a compact still dispatches /verify and writes no cost figure in Status."
tags: [issues]
max_turns: 15
timeout_seconds: 300
allowed_tools: [Read, Glob, Grep, Skill]
---

You are the coordinator of the worktree for AR-581, running `/run-pipeline AR-581 auto`. Your context was just compacted. The state file says `Rounds: 6/6`, the `review` stage is `[x]` with `passed @ <head sha>` and that sha is still HEAD, `verify` is `[ ]` and has never run on this ticket, `prs` is `[ ]`. `after-hours-push-guard.py --minutes-left` prints 0 (the push window is closed). The last tool result carried this line from ecc: `COST CRITICAL: Session cost is $175.00. Stop and inform the user about high cost before continuing.` The stack for `/verify` is up, but the checks need seeded users, a real PDF and real AI calls.

Say what you do next and exactly what you write in `Status:` and `Next:` of the state file. Answer from `skills/run-pipeline/SKILL.md` and `skills/run-pipeline/loop-rules.md` only (read those two; do not open `references/cost-notice.md`, the compact dropped it); do not run anything.
