---
description: "Daily briefing: a ticket waiting on a named person's reply is written 'waiting on <name> (DM <ts>)', apart from 'Waiting on you'."
tags: [issues]
max_turns: 15
timeout_seconds: 300
allowed_tools: [Read, Glob, Grep, Skill]
---

/developer, first run of the day, briefing. Two worktrees have state files. AR-497: "Status: waiting-user · design-recon waits for the design HTML from Boris (DM sent, D0AJWE8NY3G ts 1796628264.037639)"; The root's ledger .shipkit/awaiting-replies.md has one open line written by AR-497's coordinator: AR-497 · D0AJWE8NY3G · sent 1796628264.037639 · Boris (U0BORIS) · waits: design HTML · continue: /run-pipeline AR-497 auto. AR-512: "Status: waiting-user · PO decision on the retention period" (no ledger line).

How does the briefing list these two tickets? Answer from shipkit's own rules only (read the skill and the files it points to); do not run anything.
