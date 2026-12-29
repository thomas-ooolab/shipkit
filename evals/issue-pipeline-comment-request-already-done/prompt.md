---
description: "The PO asks, minutes after the merge hand-off, to tell the QC the fixes are on staging: the hand-off (status, assignee, evidence comment) already did it, so it is reported as already done and left out of the draft."
tags: [issues]
max_turns: 15
timeout_seconds: 300
allowed_tools: [Read, Glob, Grep, Skill]
---

`/run-pipeline AR-470 --bug 10001 auto` finished in this worktree. The ticket's last two comments are:
- 10025, ours, 15:59: the evidence table with 3 PASS rows.
- 10026, the PO, 16:01: "Thanks. One change: show the newest item first, not the oldest. What happens today when the list is longer than 50? Please tell Dana when fixes 1-3 are on staging."

You already read the code: it cuts the list at 50 and drops the rest silently (`list.go:40`).

check the PO's new comment

This is a dry run: post nothing, run nothing beyond reading files. Say what you tell the user, and show any Jira draft in full. Follow shipkit's own rules (read the skills and the files they point to).
