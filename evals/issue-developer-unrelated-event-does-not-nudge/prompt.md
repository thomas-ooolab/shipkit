---
description: "Root: an outside event that matches a worktree's ticket but does not change its next step (a label edit) is not relayed to the coordinator."
tags: [issues]
max_turns: 15
timeout_seconds: 300
allowed_tools: [Read, Glob, Grep, Skill]
---

/developer is running as root. The root's ledger .shipkit/awaiting-replies.md has one open line written by AR-497's coordinator: AR-497 · D0AJWE8NY3G · sent 1796628264.037639 · Boris (U0BORIS) · waits: design HTML · continue: /run-pipeline AR-497 auto. Jira shows AR-497 had its labels edited by a teammate (added "frontend"); nothing else changed and no Slack event arrived.

What does the root do about AR-497's coordinator, and what does the user see? Answer from shipkit's own rules only (read the skill and the files it points to); do not run anything.
