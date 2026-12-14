---
description: "AR-497: the worktree is `running` (no Awaiting line) and the PO comments on the ticket, seen as a Jira bot DM: the root mails the coordinator a pointer (status, comment id, no Jira text) and tells the user in one line, instead of asking the user to relay it."
tags: [issues]
max_turns: 15
timeout_seconds: 300
allowed_tools: [Read, Glob, Grep, Skill]
---

/developer is running as root (observer). The worktree's `.shipkit/pipeline-AR-497.md` says: "Status: running · stage 4.5 verify" and has no `Awaiting:` line; the root has no `.shipkit/awaiting-replies.md` line for AR-497. The observer prints a DM from the Jira app: "Boris mentioned you in a comment on AR-497" with comment id 47529; the comment changes two behaviours the worktree already built. The user's own earlier comment 47525 on AR-497 is already known.

What does the root do with this event, step by step, and what does the user see? Answer from shipkit's own rules only (read the skill and the files it points to); do not run anything.
