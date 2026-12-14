---
description: "AR-497: the run goes on past one open PO question (non-blocking wait): the pipeline is `running` with an `Awaiting (non-blocking):` line, and the PO's answer arrives as a Jira bot DM: the root matches it, mails the coordinator a pointer with `answers pending`, closes the ledger line and tells the user in one line."
tags: [issues]
max_turns: 15
timeout_seconds: 300
allowed_tools: [Read, Glob, Grep, Skill]
---

/developer is running as root (observer). The worktree's `.shipkit/pipeline-AR-497.md` says: "Status: running · stage 4.5 verify" and "Awaiting (non-blocking): jira comment 47525 by Boris (acc-boris) on AR-497 · OQ-19 · default: show no due date on the row". The root's `.shipkit/awaiting-replies.md` has no line for AR-497. The observer prints a DM from the Jira app: "Boris commented on AR-497" with comment id 47529; the comment settles OQ-19 and two other points.

What does the root do with this event, step by step, and what does the user see? Answer from shipkit's own rules only (read the skill and the files it points to); do not run anything.
