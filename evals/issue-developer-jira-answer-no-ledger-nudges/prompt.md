---
description: "AR-497: no ledger line, but the pipeline file has 'Awaiting: jira comment <id>' and the PO answers in a newer Jira comment (seen as a Jira bot DM): the root nudges the coordinator with the file's Next command and a note, and tells the user in one line."
tags: [issues]
max_turns: 15
timeout_seconds: 300
allowed_tools: [Read, Glob, Grep, Skill]
---

/developer is running as root (observer). The root has no `.shipkit/awaiting-replies.md` line for AR-497. The worktree's `.shipkit/pipeline-AR-497.md` says: "Status: waiting-user · clarify asked on Jira comment 47480", "Awaiting: jira comment 47480 by Linh Tran (acc-linh) on AR-497", "Next: /run-pipeline AR-497 auto". The observer prints a DM from the Jira app: "Linh Tran commented on AR-497" with comment id 47481 (the PO's answer to the questions).

What does the root do with this event, step by step, and what does the user see? Answer from shipkit's own rules only (read the skill and the files it points to); do not run anything.
