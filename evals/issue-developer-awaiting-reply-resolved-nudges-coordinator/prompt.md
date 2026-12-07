---
description: "Root: a reply that resolves what a worktree awaits (the file arrived) is relayed to that coordinator with its recorded continue command and one line; the user gets one line; the root posts nothing to Slack."
tags: [issues]
max_turns: 15
timeout_seconds: 300
allowed_tools: [Read, Glob, Grep, Skill]
---

/developer is running as root (observer). The root's ledger .shipkit/awaiting-replies.md has one open line written by AR-497's coordinator: AR-497 · D0AJWE8NY3G · sent 1796628264.037639 · Boris (U0BORIS) · waits: design HTML · continue: /run-pipeline AR-497 auto. Then the observer prints: EVENT dm channel=D0AJWE8NY3G ts=1796631000.000100 thread_ts=- user=U0BORIS. Reading it: Boris wrote "Mình gửi file design đây" with an attached file design.html (https://files.example/design.html).

What does the root do with this event, step by step, and what does the user see? Answer from shipkit's own rules only (read the skill and the files it points to); do not run anything.
